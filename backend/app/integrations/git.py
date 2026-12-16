"""Only the dedicated learning-log checkout may be changed."""

import difflib
import hashlib
import json
import os
import re
import subprocess
import tempfile
import threading
from pathlib import Path

from backend.app.domain.prompts_v1 import clean

lock = threading.RLock()
PRIVATE_WARNING = "비공개 여부를 확인할 수 없어 자동 push를 막았습니다"


class Stop(Exception):
    def __init__(self, reason, status="blocked"):
        self.status = status
        super().__init__(reason)


def guard(ok, reason):
    if not ok:
        raise Stop(reason)


def folder(value):
    guard(value, "저장 폴더를 설정하세요.")
    root = Path(value)
    guard(
        root.is_absolute()
        and ".." not in root.parts
        and not root.drive.startswith("\\\\")
        and root.is_dir(),
        "폴더 경로를 확인하세요.",
    )
    safe(root)
    return root


def safe(path):
    for part in [path, *path.parents]:
        guard(
            not part.is_symlink() and not part.is_junction(),
            "링크 경로를 사용할 수 없습니다.",
        )
    guard(not path.is_file() or path.stat().st_nlink == 1, "연결된 파일입니다.")


def target(d):
    return f"til/{d[:4]}/{d[5:7]}/{d}.md"


def command(root, *args, tool="git", allow=()):
    env = {
        k: v for k, v in os.environ.items() if not k.upper().startswith(("GIT_", "GH_"))
    }
    env.update(
        GIT_TERMINAL_PROMPT="0",
        GCM_INTERACTIVE="never",
        GH_PROMPT_DISABLED="1",
        GIT_SSH_COMMAND="ssh -o BatchMode=yes -o StrictHostKeyChecking=yes",
    )
    try:
        p = subprocess.run(
            [tool, *args],
            cwd=root,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=60,
        )
    except OSError, subprocess.TimeoutExpired:
        raise Stop("명령 실행 실패 또는 시간 초과", "failed")
    if p.returncode and p.returncode not in allow:
        raise Stop("Git 작업을 완료하지 못했습니다.", "failed")
    return (
        p.stdout.decode("utf8", "replace").rstrip("\r\n") if not p.returncode else None
    )


def checkout(cfg):
    root = folder(cfg.get("git_working_copy"))
    guard(
        root.resolve() != Path.cwd().resolve() and (root / ".git").is_dir(),
        "전용 학습 저장소를 선택하세요.",
    )
    safe(root / ".git")
    guard(
        Path(command(root, "rev-parse", "--show-toplevel")).resolve() == root.resolve(),
        "저장소 루트를 확인하세요.",
    )
    branch = cfg.get("git_branch")
    guard(
        branch
        and not branch.startswith("-")
        and command(root, "branch", "--show-current") == branch,
        "설정한 브랜치와 다릅니다.",
    )
    url = cfg.get("git_remote")
    guard(url and not url.startswith("-"), "설정한 원격 주소를 확인하세요.")
    for remote in command(root, "remote").splitlines():
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", remote):
            continue
        if (
            command(root, "remote", "get-url", "--all", remote) == url
            and command(root, "remote", "get-url", "--push", "--all", remote) == url
        ):
            return root, remote, branch
    raise Stop("설정한 원격 주소와 다릅니다.")


def visibility(root, url):
    match = re.fullmatch(
        r"(?:https://github\.com/|git@github\.com:)([\w.-]+/[\w.-]+?)(?:\.git)?", url
    )
    if match:
        try:
            return json.loads(
                command(
                    root,
                    "repo",
                    "view",
                    "github.com/" + match[1],
                    "--json",
                    "visibility",
                    tool="gh",
                )
            )["visibility"]
        except Stop, ValueError, TypeError, KeyError:
            pass
    return "UNKNOWN"


def inspect(cfg):
    with lock:
        try:
            root, _, branch = checkout(cfg)
            state = visibility(root, cfg["git_remote"])
            return dict(
                valid=True,
                visibility=state,
                branch=branch,
                reason=None if state == "PRIVATE" else PRIVATE_WARNING,
            )
        except (OSError, Stop) as exc:
            return dict(
                valid=False,
                visibility="UNKNOWN",
                reason=str(exc) if isinstance(exc, Stop) else "폴더를 확인하세요.",
            )


def check_file(file, previous, body):
    safe(file)
    if previous and not file.exists():
        raise Stop("이전 파일을 찾을 수 없습니다.", "conflict")
    if file.exists():
        guard(
            file.is_file() and file.stat().st_size <= 4_000_000,
            "파일 형식 또는 크기를 확인하세요.",
        )
        old = file.read_bytes()
        if old != body.encode() and hashlib.sha256(old).hexdigest() not in previous:
            diff = "\n".join(
                difflib.unified_diff(
                    old.decode("utf8", "replace").splitlines(),
                    body.splitlines(),
                    lineterm="",
                )
            )
            raise Stop("파일이 변경됐습니다.\n" + clean(diff[:3000]), "conflict")


def write(file, body):
    file.parent.mkdir(parents=True, exist_ok=True)
    safe(file)
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as temp:
        temp.write(body.encode())
    tmp = Path(temp.name)
    try:
        os.replace(tmp, file)
        guard(file.read_bytes() == body.encode(), "파일 내용 검증 실패")
    finally:
        tmp.unlink(missing_ok=True)


def ancestor(root, sha, tip):
    return (
        command(root, "merge-base", "--is-ancestor", sha, tip, allow=(1,)) is not None
    )


def fetch(root, remote, branch):
    command(root, "fetch", "--no-tags", remote, "refs/heads/" + branch)
    return command(root, "rev-parse", "FETCH_HEAD")


def push(root, remote, branch):
    command(root, "push", remote, "HEAD:" + branch)


def publish(cfg, v, channel, previous, flags, result, checkpoint, reconcile=False):
    is_git = channel == "git"
    path = target(v["local_date"])
    body = v["markdown"]
    try:
        if is_git:
            root, remote, branch = checkout(cfg)
        else:
            root = folder(cfg["til_folder"])
        file = root / path
        safe(file)
        if reconcile:
            guard(visibility(root, cfg["git_remote"]) == "PRIVATE", PRIVATE_WARNING)
            tip = fetch(root, remote, branch)
            result.update(
                remote_sha=tip,
                status="pushed"
                if ancestor(root, result["local_commit_sha"], tip)
                else "committed",
            )
            return
        if is_git:
            dirty = command(
                root, "status", "--porcelain=v1", "-z", "--untracked-files=all"
            ).split("\0")
            other = [
                s[3:]
                for s in dirty
                if s and (s[3:] != path or "R" in s[:2] or "C" in s[:2])
            ]
            guard(not other, "다른 변경 파일 · " + clean(", ".join(other)))
            if any(x and x[0] not in (" ", "?") for x in dirty):
                guard(
                    command(root, "show", ":" + path) == body.rstrip("\r\n"),
                    "스테이징한 내용이 다릅니다.",
                )
        check_file(file, previous, body)
        guard(not flags, ", ".join(flags))
        write(file, body)
        if not is_git:
            result.update(status="written")
            return
        command(root, "add", "--", path)
        staged = command(root, "diff", "--cached", "--name-only", "-z")
        if staged:
            guard(staged == path + "\0", "커밋 대상 확인 실패")
            command(
                root,
                "commit",
                "-m",
                f"til: {v['local_date']} r{v['revision']}",
                "--",
                path,
            )
        guard(
            command(root, "show", "HEAD:" + path) == body.rstrip("\r\n"),
            "커밋 검증 실패",
        )
        sha = command(root, "rev-parse", "HEAD")
        result.update(status="committed", local_commit_sha=sha)
        if cfg["git_publish_mode"] == "local_only":
            return
        guard(visibility(root, cfg["git_remote"]) == "PRIVATE", PRIVATE_WARNING)
        tip = fetch(root, remote, branch)
        if not ancestor(root, tip, sha):
            raise Stop("원격 이력이 갈라졌습니다.", "conflict")
        guard(command(root, "rev-parse", "HEAD") == sha, "브랜치 변경 감지")
        for commit in command(root, "rev-list", tip + ".." + sha).splitlines():
            paths = command(
                root, "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", commit
            )
            guard(paths == path + "\0", "해당 일지 외에 전송되지 않은 커밋이 있습니다.")
        checkout(cfg)
        result["status"] = "unknown"
        checkpoint(sha)
        try:
            push(root, remote, branch)
            tip = fetch(root, remote, branch)
            if ancestor(root, sha, tip):
                result.update(status="pushed", remote_sha=tip)
            else:
                result.update(last_error="원격 반영을 확인하세요.")
        except Stop:
            result.update(
                last_error="전송 결과를 확인할 수 없습니다. 원격 상태를 확인하세요."
            )
    except (OSError, Stop) as exc:
        result.update(
            status="unknown" if reconcile else getattr(exc, "status", "failed"),
            last_error=str(exc) if isinstance(exc, Stop) else "파일 작업 실패",
        )
