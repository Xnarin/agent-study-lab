import pytest
from test_evidence import answer


@pytest.mark.at("AT-71")
def test_token(api):
    token = api.headers.pop("x-asl-token")
    for method in ("POST", "PATCH", "PUT", "DELETE"):
        assert api.request(method, "/api/settings").status_code == 403
        assert (
            api.request(
                method, "/api/settings", headers={"x-asl-token": "wrong"}
            ).status_code
            == 403
        )
    assert api.patch(
        "/api/settings", headers={"x-asl-token": token}, json={"provider": "bridge"}
    ).is_success


@pytest.mark.at("AT-46", "AT-56", "AT-75")
def test_gate(api, monkeypatch, db):
    assert api.post("/api/auth/native/start").status_code == 503
    assert api.get("/api/models").json()["items"] == []
    assert api.patch("/api/settings", json={"provider": "native"}).status_code == 422
    monkeypatch.setenv("ASL_PROVIDER", "mock")
    a = answer(api, fixture="timeout")
    assert a["answer_text"] and a["evaluation_state"] == "pending"
    monkeypatch.setenv("ASL_MOCK_VERIFIED", "1")
    assert api.get("/api/auth/native/status").json()["mock_verified"]
    with db() as d:
        assert d.get("attempts", a["id"])["evaluation_state"] == "pending"
    batch = api.send_data("evaluations/run-pending", attempt_ids=[a["id"], "missing"])
    assert batch["items"] == [
        dict(id=a["id"], evaluation_state="evaluated"),
        dict(id="missing", error="not_found"),
    ]
    summary = api.send_data(
        "sessions/" + a["session_id"] + "/finish",
        expected_row_version=2,
        summary_fixture="quota",
    )["summary"]
    assert (
        summary["generator"] == "template" and a["answer_text"] in summary["markdown"]
    )
    monkeypatch.setenv("ASL_MOCK_BUDGET", "1")
    assert api.get("/api/auth/native/status").json()["automatic_paused"]
    b = answer(api)
    with db() as d:
        assert len(d.rows("select * from ai_calls")) == 3
    assert b["evaluation_state"] == "pending"
    assert (
        api.send_data("attempts/" + b["id"] + "/evaluate")["items"][0][
            "evaluation_state"
        ]
        == "evaluated"
    )
