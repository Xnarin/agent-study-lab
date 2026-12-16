import pytest


@pytest.mark.at("AT-39")
def test_security(api, caplog):
    for headers in [
        {"Host": "localhost.attacker.invalid:8765"},
        {"Origin": "https://attacker.invalid"},
        {"Host": "127.0.0.1.attacker.invalid"},
        {"Origin": "null"},
    ]:
        r = api.post(
            "/api/sessions",
            headers={**headers, "Authorization": "Bearer secret-test-token"},
            json={},
        )
        assert r.status_code == 403 and "access-control-allow-origin" not in r.headers
        assert set(r.json()) == {"code", "message", "request_id", "retryable"}
    assert "secret-test-token" not in caplog.text


@pytest.mark.at("AT-27", "AT-28")
def test_provider_errors(api, monkeypatch):
    monkeypatch.setenv("ASL_PROVIDER", "mock")
    for fixture in ("quota", "not_entitled"):
        s = api.send_data("sessions", mode="free")
        path = "sessions/" + s["id"]
        api.send_data(
            path + "/turns", expected_row_version=1, body="질문", fixture=fixture
        )
        state = api.get("/api/" + path + "?include_mock=true").json()
        assert (
            state["turn"]["error_code"] == fixture
            and state["turn"]["provider_kind"] == "mock"
        )
        assert state["messages"][-1]["role"] == "user"
        assert (
            api.send_data(path + "/finish", expected_row_version=2)["summary"][
                "generator"
            ]
            == "mock"
        )


@pytest.mark.at("AT-77", "AT-39")
def test_error_envelope(api):
    from uuid import uuid4

    rid = str(uuid4())
    response = api.post("/api/sessions", json={"mode": "invalid", "request_id": rid})
    assert response.status_code == 422 and response.json()["request_id"] == rid
    assert api.get("/api/unknown").json()["code"] == "not_found"
    assert (
        api.post(
            "/api/sessions",
            json={"request_id": str(uuid4()), "mode": "learn", "concept_id": []},
        ).status_code
        == 422
    )
