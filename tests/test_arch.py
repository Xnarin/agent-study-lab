import ast
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

pytestmark = pytest.mark.at("AT-59")


def test_boundaries():
    for file in Path("backend/app").rglob("*.py"):
        src = file.read_text(encoding="utf8")
        assert not re.search(
            "API_KEY|openai|anthropic|google.genai", src, re.IGNORECASE
        ), f"R-GEN-04 remove paid client {file}"
        layer = file.parts[2]
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.ImportFrom):
                names = [n.module or ""] + [a.name for a in n.names]
            elif isinstance(n, ast.Import):
                names = [a.name for a in n.names]
            else:
                continue
            for name in names:
                parts = set(name.split("."))
                forbidden = {
                    "domain": {
                        "app",
                        "services",
                        "providers",
                        "db",
                        "api",
                        "integrations",
                    },
                    "providers": {"db", "services"},
                    "api": {"db", "domain", "providers", "integrations"},
                }.get(layer, set())
                assert not parts & forbidden, f"R-ARCH-04 move {name} from {file}"
                if "integrations/git" not in file.as_posix():
                    assert "subprocess" not in parts, (
                        f"R-AI-19 remove subprocess {file}"
                    )
                if not re.search("providers/native|integrations/auth", file.as_posix()):
                    assert (
                        not parts
                        & {
                            "requests",
                            "httpx",
                            "aiohttp",
                            "socket",
                            "urllib3",
                            "urlopen",
                        }
                        and name != "urllib.request"
                    ), f"R-ARCH-04 remove network {file}"


def test_loopback():
    assert 'host="127.0.0.1"' in Path("backend/app/main.py").read_text(
        encoding="utf8"
    ), "R-SEC-01 bind loopback"
    c = TestClient(app)
    assert (
        c.get("/api/health").status_code == 403
        and c.post("http://localhost:8765/api/settings").status_code == 403
    ), "R-SEC-01 enforce Host/Origin"


def test_enums():
    import json

    from backend.app.domain.enums import VALUES

    spec = Path("docs/STATES_AND_ENUMS.md").read_text(encoding="utf8")
    enums = {
        k: re.findall(r"^\| `([\w]+)` \|", v, re.MULTILINE)
        for k, v in re.findall(r"### `(\w+)`\n(.*?)(?=\n##)", spec, re.DOTALL)
    }
    source = (
        Path("frontend/src/enums.ts").read_text().split("=", 1)[1].split("as const")[0]
    )
    ts = json.loads(re.sub(r",\s*([}\]])", r"\1", re.sub(r"(\w+):", r'"\1":', source)))
    assert VALUES == enums == ts, (
        "R-DATA-03 regenerate both enums from STATES_AND_ENUMS"
    )


def test_routes():
    spec = Path("docs/API.md").read_text(encoding="utf8")
    expected = set(re.findall(r"\| (\w+) \| (/api/[^ ]+) \| A0 \|", spec))
    actual = {(m, r.path) for r in app.routes for m in getattr(r, "methods", [])}
    assert actual <= expected, "R-API-01 remove undocumented routes"


@pytest.mark.at("AT-76")
def test_schema(db):
    spec = Path("docs/DATA_MODEL.md").read_text(encoding="utf8")
    expected = set(re.findall(r"### `(\w+)` · A0", spec))
    with db() as d:
        tables = {
            r["name"]
            for r in d.rows("select name from sqlite_master where type='table'")
        }
        assert tables == expected | {"alembic_version"}, (
            "R-DATA-03 migrate only A0 tables"
        )
        for table in expected:
            assert not {r["name"] for r in d.rows(f"pragma table_info({table})")} & {
                "level",
                "mastery",
                "retention",
                "stale",
            }, "R-DATA-02 derive on read"
        assert (
            d.one("pragma foreign_keys")["foreign_keys"]
            and d.one("pragma journal_mode")["journal_mode"] == "wal"
        )
