import subprocess

import pytest
from test_til import edit, lab, today

from backend.app.integrations import git


def cli(root, *args):
    return subprocess.check_output(["git", *args], cwd=root).decode().strip()


@pytest.fixture
def repo(tmp_path, api, monkeypatch):
    root = tmp_path / "전용 일지"
    remote = tmp_path / "origin.git"
    root.mkdir()
    cli(root, "init", "-b", "main")
    cli(root, "config", "user.name", "fixture")
    cli(root, "config", "user.email", "fixture@example.invalid")
    cli(root, "config", "core.autocrlf", "false")
    cli(root, "commit", "--allow-empty", "-m", "initial")
    cli(tmp_path, "clone", "--bare", str(root), str(remote))
    cli(root, "remote", "add", "origin", str(remote))

    def transport(path, name, branch):
        assert path == root and name == "origin" and branch == "main"
        cli(remote, "fetch", str(root), "refs/heads/main:refs/heads/main")

    monkeypatch.setattr(git, "push", transport)
    monkeypatch.setattr(git, "visibility", lambda *_: "PRIVATE")
    cfg = dict(
        git_working_copy=str(root),
        git_branch="main",
        git_remote=str(remote),
        til_folder=str(tmp_path),
    )
    assert api.patch("/api/settings", json=cfg).is_success
    assert api.post("/api/settings/git/verify").json()["valid"]
    lab(api)
    api.send_data("day/close")
    assert (tmp_path / git.target(today())).exists()
    return root, remote, transport


def publish(api, n=1):
    return api.send_data("til/" + today() + "/publish", revision=n, channel="git")


@pytest.mark.at("AT-33", "AT-34")
def test_block(api, repo):
    root, _, _ = repo
    before = cli(root, "rev-parse", "HEAD")
    other = root / "unrelated"
    other.write_text("staged")
    cli(root, "add", "--", "unrelated")
    other.write_text("modified")
    state = cli(root, "status", "--porcelain")
    r = publish(api)
    assert r["status"] == "blocked" and "unrelated" in r["last_error"]
    assert (
        cli(root, "status", "--porcelain") == state
        and cli(root, "rev-parse", "HEAD") == before
    )
    cli(root, "switch", "-c", "other")
    assert "브랜치" in publish(api)["last_error"]


@pytest.mark.at("AT-34")
@pytest.mark.parametrize("visibility", ["UNKNOWN", "PUBLIC"])
def test_private(api, repo, monkeypatch, visibility):
    root, remote, _ = repo
    before = cli(remote, "rev-parse", "main")
    monkeypatch.setattr(git, "visibility", lambda *_: visibility)
    assert api.patch(
        "/api/settings", json=dict(git_publish_mode="private_auto")
    ).is_success
    r = publish(api)
    assert r["status"] == "blocked" and r["local_commit_sha"]
    assert (root / git.target(today())).exists() and cli(
        remote, "rev-parse", "main"
    ) == before


@pytest.mark.at("AT-35", "AT-54")
def test_reconcile(api, repo, monkeypatch):
    root, remote, send = repo
    api.patch("/api/settings", json=dict(git_publish_mode="private_auto"))

    def uncertain(*args):
        send(*args)
        raise git.Stop("timeout")

    monkeypatch.setattr(git, "push", uncertain)
    r = publish(api)
    assert r["status"] == "unknown" and publish(api)["status"] == "unknown"
    assert (
        api.send_data("til/" + today() + "/reconcile", revision=1)["status"] == "pushed"
    )
    monkeypatch.setattr(git, "push", send)
    edit(api, today(), 1, markdown="# 직접 작성")
    assert publish(api, 2)["status"] == "pushed"
    target = git.target(today())
    assert cli(remote, "show", "main:" + target) == "# 직접 작성"
    assert cli(root, "rev-list", "--count", "HEAD", "--", target) == "2"
    assert len(api.get("/api/til/" + today()).json()["revisions"]) == 2


@pytest.mark.at("AT-35")
def test_diverged(api, repo, monkeypatch):
    root, remote, _ = repo
    api.patch("/api/settings", json=dict(git_publish_mode="private_auto"))

    def fail(*args):
        raise git.Stop("interrupted")

    monkeypatch.setattr(git, "push", fail)
    assert publish(api)["status"] == "unknown"
    assert (
        api.send_data("til/" + today() + "/reconcile", revision=1)["status"]
        == "committed"
    )
    cli(root, "switch", "-c", "other", "HEAD~1")
    cli(root, "commit", "--allow-empty", "-m", "different")
    cli(remote, "fetch", str(root), "other:main")
    cli(root, "switch", "main")
    assert publish(api)["status"] == "conflict"
    assert cli(root, "rev-list", "--count", "HEAD") == "2"


@pytest.mark.at("AT-32", "AT-33")
def test_manual_conflict(api, repo):
    root, _, _ = repo
    f = root / git.target(today())
    f.parent.mkdir(parents=True)
    f.write_text("manual")
    assert publish(api)["status"] == "conflict" and f.read_text() == "manual"
    edit(api, today(), 1, markdown="# password=fixture_only")
    assert (
        api.send_data("til/" + today() + "/publish", revision=2, channel="local_file")[
            "status"
        ]
        == "blocked"
    )


@pytest.mark.at("AT-33", "AT-34")
def test_paths_and_settings(api, repo, tmp_path):
    root, remote, _ = repo
    assert (
        api.patch(
            "/api/settings", json={"git_remote": "https://name:dummy@example.invalid"}
        ).status_code
        == 422
    )
    for config in (
        dict(git_working_copy=str(root / ".." / root.name)),
        dict(git_working_copy=str(root), git_remote=str(remote) + "x"),
    ):
        assert api.patch("/api/settings", json=config).is_success
        assert publish(api)["status"] == "blocked"
    assert not (root / git.target(today())).exists()


@pytest.mark.at("AT-35")
def test_durable_unknown_before_transport(api, repo, db, monkeypatch):
    api.patch("/api/settings", json=dict(git_publish_mode="private_auto"))

    def crash(*args):
        with db() as d:
            row = d.one("select * from publications where channel='git'")
            assert row["status"] == "unknown" and row["local_commit_sha"]
        raise RuntimeError("interrupted")

    monkeypatch.setattr(git, "push", crash)
    with pytest.raises(RuntimeError, match="interrupted"):
        publish(api)
    from backend.app.services.sessions import startup

    startup()
    assert publish(api)["status"] == "unknown"
    assert (
        api.send_data("til/" + today() + "/reconcile", revision=1)["status"]
        == "committed"
    )
