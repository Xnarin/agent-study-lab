import pytest


@pytest.mark.at("AT-01", "AT-55", "AT-77", "AT-28")
def test_views(api, monkeypatch):
    settings = api.get("/api/settings").json()
    assert (
        settings["timezone"] == "Asia/Seoul"
        and settings["default_time_budget_minutes"] == 25
    )
    assert api.patch("/api/settings", json={"secret": "x"}).status_code == 422
    assert api.patch(
        "/api/settings", json={"default_time_budget_minutes": 50}
    ).is_success
    assert api.get("/api/concepts?limit=101").status_code == 422
    first = api.get("/api/concepts?limit=1").json()
    assert first["cursor"] == 1 and first["items"][0]["id"] == "cs.process_thread"
    assert api.get("/api/concepts?cursor=1&limit=1").json()["items"][0]["missing"]
    monkeypatch.setenv("ASL_PROVIDER", "mock")
    s = api.send_data("sessions", mode="learn", concept_id="cs.process_thread")
    api.send_data("sessions/" + s["id"] + "/finish", expected_row_version=1)
    assert not api.get("/api/sessions").json()["items"]
    assert api.get("/api/sessions?include_mock=true").json()["items"][0]["is_mock"]
    today = api.get("/api/today").json()
    assert (
        today["budget"] == 50
        and today["recommendation"]["id"] == "cs.process_thread"
        and not today["recent"]
        and not today["due"]
    )
    assert not api.get("/api/concepts/cs.process_thread").json()["notes"]
