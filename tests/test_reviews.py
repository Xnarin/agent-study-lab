import json
import shutil
import uuid

import pytest
from test_evidence import answer

from backend.app.db.seed import seed
from backend.app.services import reviews


@pytest.mark.at("AT-07", "AT-14", "AT-15", "AT-16", "AT-17", "AT-27")
def test_schedule(api, db, monkeypatch, tmp_path):
    a = answer(api)
    sid = a["session_id"]
    with db() as d:
        q = d.one(
            "select id from questions where concept_id='cs.process_thread' and task_type='application'"
        )
    api.send_data(
        "sessions/" + sid + "/actions",
        action="present_question",
        question_id=q["id"],
        expected_row_version=2,
    )
    t = api.send_data(
        "sessions/" + sid + "/turns",
        answer_to_question_id=q["id"],
        body="적용",
        expected_row_version=3,
    )
    app = api.get("/api/attempts/" + t["attempt_id"]).json()
    assert app["task_type"] == "application" and app["timing"] == "unspecified"
    with db() as d:
        assert not d.rows("select * from review_events")
    due = api.get("/api/reviews/due").json()["items"]
    assert len(due) == 1 and "expected_answer_ko" not in due[0]
    cid = due[0]["id"]
    path = "reviews/" + cid
    result = api.send_data(path + "/answer", skip=True, expected_row_version=1)
    assert (
        result["timing"] == "delayed"
        and result["assistance"] == "answer_seen"
        and result["expected_answer_ko"]
    )
    data = dict(attempt_id=result["id"], expected_row_version=1, rating="good")
    with monkeypatch.context() as m:
        m.setattr(reviews, "schedule", lambda *args: 1 / 0)
        assert (
            api.post(
                "/api/" + path + "/rate",
                json=dict(**data, request_id=str(uuid.uuid4())),
            ).status_code
            == 503
        )
    assert api.get("/api/reviews/due").json()["items"] == due
    data["request_id"] = str(uuid.uuid4())
    r = api.send_data(path + "/rate", **data)
    assert r == api.send_data(path + "/rate", **data)
    assert (
        r["card"]["due_at"]
        == json.loads(r["event"]["next_state_json"])["due"]
        > r["event"]["reviewed_at"]
    )
    assert (
        api.post(
            "/api/" + path + "/rate", json={**data, "request_id": str(uuid.uuid4())}
        ).json()["code"]
        == "stale_version"
    )
    root = tmp_path / "seeds"
    shutil.copytree("seeds", root)
    p = root / "concepts/cs.process_thread.yaml"
    p.write_text(
        p.read_text(encoding="utf8").replace(
            "content_version: 1", "content_version: 2"
        ),
        encoding="utf8",
    )
    seed(root)
    with db() as d:
        assert d.get("review_cards", cid)["status"] == "suspended"
        assert d.one("select * from review_cards where status='active'")[
            "question_id"
        ].endswith("@2")
        assert d.rows("select * from review_events") == [r["event"]]
