import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy.exc import IntegrityError

from backend.app.db.seed import seed
from backend.app.db.store import uid


@pytest.mark.at("AT-53", "AT-76")
def test_seed(db, tmp_path):
    with db(True) as d:
        d.update(
            "concepts",
            "cs.memory",
            priority_override="P2",
            user_aliases_json='["사용자"]',
        )
        before = d.rows("select * from questions")
        assert all(
            re.fullmatch(r"\w+\.\w+\.q\.\w+@\d+", q["id"])
            and q["created_at"].endswith("+00:00")
            for q in before
        )
        assert re.fullmatch("ses_[0-7][0-9A-HJKMNP-TV-Z]{25}", uid("ses"))
    seed()
    root = tmp_path / "seeds"
    shutil.copytree("seeds", root)
    p = root / "curriculum.yaml"
    p.write_text(
        "\n".join(
            line
            for line in p.read_text(encoding="utf8").splitlines()
            if "id: cs.memory," not in line
        ),
        encoding="utf8",
    )
    seed(root)
    with db() as d:
        assert d.rows("select * from questions") == before
        c = d.get("concepts", "cs.memory")
        assert (
            c["archived"]
            and c["priority_override"] == "P2"
            and c["user_aliases_json"] == '["사용자"]'
        )
        assert d.rows("select distinct provenance from sources") == [
            {"provenance": "link_only"}
        ]


@pytest.mark.at("AT-26")
def test_edges(db):
    with db(True) as d:
        for a, b in [
            ("cs.process_thread", "cs.async_concurrency"),
            ("cs.async_concurrency", "cs.process_thread"),
        ]:
            d.put(
                "concept_edges",
                conflict="ignore",
                source_id=a,
                target_id=b,
                kind="related",
            )
        with pytest.raises(IntegrityError, match="cycle: cs.async_concurrency"):
            d.put(
                "concept_edges",
                source_id="cs.async_concurrency",
                target_id="cs.process_thread",
                kind="prerequisite",
            )


@pytest.mark.at("AT-57", "AT-26")
def test_spec(tmp_path):
    for name in ("seeds", "docs", "evals"):
        shutil.copytree(name, tmp_path / name)

    def check(root):
        return subprocess.run(
            [sys.executable, "-X", "utf8", "scripts/check_spec.py", str(root)],
            capture_output=True,
            text=True,
            encoding="utf8",
            check=False,
        )

    assert check(Path.cwd()).returncode == 0
    p = tmp_path / "seeds/curriculum.yaml"
    original = p.read_text(encoding="utf8")
    for old, new, error in [
        ("src.ostep", "src.missing", "unknown source"),
        (
            "ko: 프로세스와 스레드",
            "prereq: [cs.async_concurrency], ko: 프로세스와 스레드",
            "prerequisite cycle",
        ),
        ("priority: P0", "priority: bad", "priority"),
    ]:
        p.write_text(original.replace(old, new, 1), encoding="utf8")
        result = check(tmp_path)
        assert result.returncode and error in result.stdout + result.stderr, (
            result.stdout
        )


@pytest.mark.at("AT-76", "AT-53")
def test_upgrade_preserves_messages(db_path):
    from alembic import command
    from alembic.config import Config

    from backend.app.db.store import current, migrate, transaction
    from backend.app.services.sessions import add, create

    cfg = Config()
    cfg.set_main_option("script_location", "backend/app/db/migrations")
    with current().begin() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "a0")
    seed()
    with transaction(True) as d:
        s = create(d, dict(mode="free"))
        mid = add(d, s["id"], "chat", "이전 학습 기록", "user", origin="app_user")
    migrate()
    seed()
    with transaction() as d:
        m = d.get("session_messages", mid)
        assert m["body"] == "이전 학습 기록" and m["intake_item_id"] is None
        assert d.one("select version_num from alembic_version")["version_num"] == "a1"
        assert not d.rows("pragma foreign_key_check")
