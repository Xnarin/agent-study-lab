import re
from pathlib import Path

import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "at(*ids): acceptance IDs")


def pytest_collection_finish(session):
    covered = set()
    spec = Path("docs/ACCEPTANCE_TESTS.md").read_text(encoding="utf8")
    for item in session.items:
        mark = item.get_closest_marker("at")
        if not mark or not all(f"| {i} |" in spec for i in mark.args):
            raise pytest.UsageError(f"Add valid AT markers to {item.name}")
        covered.update(mark.args)
    if session.config.option.collectonly:
        for phase in ("A0", "A1", "B", "C"):
            ids = set(re.findall(r"\| (AT-\d+) \| " + phase + r" \|", spec))
            print(
                phase,
                len(ids & covered),
                "/",
                len(ids),
                "missing",
                sorted(ids - covered),
            )


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "app.db"
    monkeypatch.setenv("ASL_DB_PATH", str(path))
    return path


@pytest.fixture
def db(db_path):
    from backend.app.db.seed import seed
    from backend.app.db.store import migrate, transaction

    migrate()
    seed()
    return transaction
