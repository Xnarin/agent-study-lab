import pytest

from backend.app.domain.prompts_v1 import clean
from backend.app.providers.mock import Failure
from backend.app.services.calls import structured


@pytest.mark.at("AT-83", "AT-46", "AT-09")
def test_pipeline(db):
    sample = "Bearer dummy_private_value sk-dummy-token-987654321"
    assert "dummy" not in clean(sample)
    with pytest.raises(Failure):
        structured(
            "summarize_session",
            None,
            {
                "concept_ids": [],
                "output": {"markdown": sample, "concept_ids": ["invalid"]},
            },
        )
    for kind in ("summarize_session", "propose_note", "compose_til"):
        result, _ = structured(kind, None, {"concept_ids": []})
        assert result["markdown"]
    with db() as d:
        calls = d.rows("select * from ai_calls")
        assert len(calls) == 4 and "dummy" not in str(calls)
        assert calls[0]["error_code"] == "invalid_output"
        assert all(r["prompt_version"] for r in calls)


@pytest.mark.at("AT-83")
def test_native_isolation():
    import ast
    from pathlib import Path

    for file in Path("backend/app").rglob("*.py"):
        if any(k in file.as_posix() for k in ("providers/native", "integrations/auth")):
            continue
        for node in ast.walk(ast.parse(file.read_text(encoding="utf8"))):
            if isinstance(node, ast.ImportFrom):
                assert not (node.module or "").endswith((".native", ".auth")), (
                    "R-INT-02 use provider interface"
                )
