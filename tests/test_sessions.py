import uuid

import pytest


@pytest.mark.at("AT-04", "AT-13", "AT-14", "AT-48")
def test_mock(api, monkeypatch, db):
    monkeypatch.setenv("ASL_PROVIDER", "mock")
    s = api.send_data("sessions", mode="free")
    path = "sessions/" + s["id"] + "/turns"
    for i, body in enumerate(["왜?", "모르겠다"] + ["질문"] * 8 + ["중단", "시간초과"]):
        data = dict(
            request_id=str(uuid.uuid4()),
            body=body,
            expected_row_version=i + 1,
            fixture={10: "interrupted", 11: "timeout"}.get(i),
        )
        r = api.send_data(path, **data)
        assert api.send_data(path, **data) == r
        t = api.get(
            "/api/" + path + "/" + r["request_id"] + "?include_mock=true"
        ).json()
        assert t["message"]["status"] == ("complete" if i < 10 else "incomplete")
        assert t["error_code"] == data["fixture"]
    with db() as d:
        assert not d.rows("select * from attempts") and not d.rows(
            "select * from evaluations"
        )
        assert len(d.rows("select * from session_messages where role='user'")) == 12
    assert (
        api.post("/api/" + path, json={**data, "body": "변경"}).json()["code"]
        == "idempotency_mismatch"
    )


@pytest.mark.at("AT-12", "AT-77")
def test_pause(api):
    s = api.send_data("sessions", mode="recall", concept_id="cs.process_thread")
    path = "sessions/" + s["id"]
    state = api.get("/api/" + path).json()
    assert state["pending"] and "expected_answer" not in str(state)
    assert (
        api.send_data(path + "/turns", body="질문", expected_row_version=1)["turn"]
        is None
    )
    assert api.get("/api/" + path).json()["pending"] == state["pending"]
    api.send_data(path + "/actions", action="pause", expected_row_version=2)
    r = api.post(
        "/api/" + path + "/actions",
        json=dict(
            request_id=str(uuid.uuid4()), expected_row_version=2, action="resume"
        ),
    )
    assert r.status_code == 409 and r.json()["current"]["row_version"] == 3
    assert (
        api.send_data(path + "/actions", action="resume", expected_row_version=3)[
            "status"
        ]
        == "active"
    )
