import uuid

import pytest
from test_evidence import answer, assess


@pytest.mark.at("AT-14", "AT-49", "AT-50", "AT-47", "AT-52")
def test_finish(api, db):
    for cid in ["cs.process_thread", "cs.process_thread", "cs.memory"]:
        a = answer(api, cid)
        if cid == "cs.memory":
            assert a["question_id"].endswith(".q.explain@1")
        assess(api, a, ["correct"] * 2)
        path = "sessions/" + a["session_id"] + "/finish"
        data = dict(request_id=str(uuid.uuid4()), expected_row_version=2)
        result = api.send_data(path, **data)
        assert result == api.send_data(path, **data)
        assert "자기평가" in result["summary"]["markdown"]
        assert (
            api.post(
                "/api/" + path, json={**data, "expected_row_version": 3}
            ).status_code
            == 409
        )
        with db() as d:
            assert (
                len(
                    d.rows(
                        "select * from review_cards where question_id=?",
                        a["question_id"],
                    )
                )
                == 1
            )
    note = api.get("/api/notes/concepts/cs.process_thread").json()
    assert len(note["revisions"]) == 2
    assert note["current"]["markdown"].startswith(note["revisions"][1]["markdown"])
    assert (
        len([e for e in note["current"]["evidence"] if e["ref_type"] == "session"]) == 2
    )
    with db() as d:
        assert len(d.rows("select * from session_summaries")) == 3
