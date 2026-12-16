import re

from backend.app.db.store import transaction, uid
from backend.app.integrations import git
from backend.app.services import til
from backend.app.services.base import found, prepared, require, valid

DEFAULTS = dict(
    git_publish_mode="local_only",
    git_working_copy=None,
    git_branch=None,
    git_remote=None,
    til_folder=None,
    daily_close_time="22:30",
)


def validate(changes):
    for k in DEFAULTS.keys() & changes.keys():
        v = changes[k]
        valid(
            (v is None and DEFAULTS[k] is None)
            or isinstance(v, str)
            and v
            and not re.search(r"[\x00-\x1f]", v)
        )
    valid(
        changes.get("git_publish_mode", "local_only") in ("local_only", "private_auto")
    )
    valid(
        re.fullmatch(
            r"(?:[01]\d|2[0-3]):[0-5]\d", changes.get("daily_close_time", "22:30")
        )
    )
    url = changes.get("git_remote")
    if url:
        valid(
            not re.search(r"://[^/]*@|[?#]", url)
            and not url.startswith("-")
            and "::" not in url
        )


def verify():
    with transaction() as db:
        cfg = db.settings()
    result = git.inspect(cfg)
    if result["valid"]:
        with transaction(True) as db:
            db.execute(
                "update publications set attempt_count=0 where status in ('blocked','conflict','failed','committed') and attempt_count>=3"
            )
    return result


def run(d, n, channel, auto=False, reconcile=False):
    valid(channel in ("local_file", "git") and type(n) is int)
    with git.lock:
        with transaction(True) as db:
            cfg = db.settings()
            v = found(til.current(til.revisions(db, til.check_date(d))))
            if reconcile:
                v = found(
                    next((r for r in til.revisions(db, d) if r["revision"] == n), None)
                )
            require(v["revision"] == n, "stale_version")
            old = db.one(
                "select * from publications where til_revision_id=? and channel=?",
                v["id"],
                channel,
            )
            if old:
                if reconcile:
                    require(
                        old["status"] == "unknown"
                        and (old["remote"], old["branch"])
                        == (cfg["git_remote"], cfg["git_branch"])
                    )
                elif (
                    auto
                    or old["status"] in ("written", "pushed", "unknown")
                    or (
                        old["status"] == "committed"
                        and cfg["git_publish_mode"] == "local_only"
                    )
                ):
                    return old
                elif old["attempt_count"] >= 3:
                    require(False, "invalid_transition", 409, old)
            else:
                require(not reconcile)
            flags = til.reasons(db, v)
            if (
                channel == "git"
                and not reconcile
                and db.one(
                    "select id from publications where channel='git' and status='unknown' and remote=? and branch=?",
                    cfg["git_remote"],
                    cfg["git_branch"],
                )
            ):
                flags.append("이전 버전의 원격 상태를 먼저 확인하세요.")
            previous = [
                r["content_hash"]
                for r in db.rows(
                    "select p.content_hash from publications p join til_revisions t on t.id=p.til_revision_id where t.local_date=? and p.channel=? and (p.status='written' or p.local_commit_sha is not null) order by t.revision desc limit 1",
                    d,
                    channel,
                )
            ]
            id = old["id"] if old else uid("pub")
            if not reconcile:
                db.put(
                    "publications",
                    conflict="id",
                    id=id,
                    til_revision_id=v["id"],
                    channel=channel,
                    status="pending",
                    content_hash=v["content_hash"],
                    target_path=git.target(d),
                    remote=cfg["git_remote"] if channel == "git" else None,
                    branch=cfg["git_branch"] if channel == "git" else None,
                    attempt_count=old["attempt_count"] + 1 if old else 1,
                )
        result = dict(last_error=None, local_commit_sha=old and old["local_commit_sha"])

        def checkpoint(sha):
            # Persist uncertainty before the external side effect, even across process loss.
            with transaction(True) as db:
                db.update("publications", id, status="committed", local_commit_sha=sha)
                db.update(
                    "publications",
                    id,
                    status="unknown",
                    last_error="원격 반영 여부를 확인하세요.",
                )

        git.publish(cfg, v, channel, previous, flags, result, checkpoint, reconcile)
        with transaction(True) as db:
            db.update("publications", id, **result)
            return db.get("publications", id)


def publish(d, b):
    return prepared(
        "til_publish",
        d,
        b,
        lambda: run(d, b.get("revision"), b.get("channel")),
        lambda db, r: r,
    )


def automatic(result, close=False):
    v = result.get("revision") if "result" in result else result
    if not v or v["status"] != "accepted":
        return result
    with transaction() as db:
        cfg = db.settings()
        if til.current(til.revisions(db, v["local_date"]))["id"] != v["id"]:
            return result
    private = cfg["git_publish_mode"] == "private_auto"
    if cfg["til_folder"] and (private or close):
        run(v["local_date"], v["revision"], "local_file", auto=True)
    if private:
        run(v["local_date"], v["revision"], "git", auto=True)
    return result
