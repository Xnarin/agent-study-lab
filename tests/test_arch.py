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
        and c.post("http://localhost:8877/api/settings").status_code == 403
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
    expected = set(re.findall(r"\| (\w+) \| (/api/[^ ]+) \| (?:A[01]|B) \|", spec))
    actual = {(m, r.path) for r in app.routes for m in getattr(r, "methods", [])}
    assert actual == expected, "R-API-01 remove undocumented routes"


@pytest.mark.at("AT-76")
def test_schema(db):
    spec = Path("docs/DATA_MODEL.md").read_text(encoding="utf8")
    expected = set(re.findall(r"### `(\w+)` · (?:A[01]|B)", spec))
    with db() as d:
        tables = {
            r["name"]
            for r in d.rows("select name from sqlite_master where type='table'")
        }
        assert tables == expected | {"alembic_version"}, (
            "R-DATA-03 migrate only A0/A1/B tables"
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


def test_provider_calls():
    from backend.app.providers.mock import Mock, Offline

    for method in ("status", "run_turn", "run_structured", "cancel"):
        assert callable(getattr(Offline, method, None)) and callable(
            getattr(Mock, method, None)
        ), "R-ARCH-05 implement provider interface"
    calls = set()
    for file in Path("backend/app").rglob("*.py"):
        for n in ast.walk(ast.parse(file.read_text(encoding="utf8"))):
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr in ("run_turn", "run_structured")
            ):
                calls.add(n.func.attr)
                assert (
                    file.parent.name == "services"
                    and "prompt_version" in ast.unparse(n)
                ), "R-AI-08 pass prompt_version via provider"
    assert calls == {"run_turn", "run_structured"}, (
        "R-ARCH-05 separate turn and evaluation"
    )


def test_real_views_filter_mock():
    for name in ("views", "reviews"):
        module = ast.parse(
            Path("backend/app/services", name + ".py").read_text(encoding="utf8")
        )
        for node in ast.walk(module):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and re.search(
                    r"from (study_sessions|attempts|review_cards)\b", node.value, re.I
                )
            ):
                assert "is_mock" in node.value, (
                    "R-DATA-06 filter Mock in " + name + " " + node.value
                )


@pytest.mark.at("AT-29", "AT-30", "AT-60")
def test_daily_queries_filter_mock():
    from backend.app.services.library import SEARCH
    from backend.app.services.til import EVENTS

    for name in ("message", "attempt", "evaluation", "practice"):
        assert "is_mock" in EVENTS[name], f"R-DATA-06 exclude Mock from TIL {name}"
    for name in ("message", "summary", "practice"):
        assert "is_mock" in SEARCH[name], f"R-DATA-06 exclude Mock from search {name}"
    assert "generator!='mock'" in SEARCH["til"], (
        "R-DATA-06 exclude Mock TIL from search"
    )
