import pytest
from test_til import lab, today

from backend.app.services import closing


@pytest.mark.at("AT-36")
def test_catch_up(api, db):
    ids = [lab(api)["id"] for n in range(3)]
    with db(True) as d:
        for i, id in enumerate(ids):
            d.update(
                "practice_records", id, created_at=f"2026-01-0{i + 1}T01:00:00+00:00"
            )
    closing.tick("2026-01-03T13:29:00+00:00", True)
    assert len(api.get("/api/til").json()["items"]) == 2
    for _ in range(2):
        closing.tick("2026-01-03T13:30:00+00:00", True)
    with db() as d:
        assert [
            r["trigger"]
            for r in d.rows("select * from daily_closes order by local_date")
        ] == ["catch_up", "catch_up", "scheduled"]
        assert len(d.rows("select * from til_revisions")) == 3
    assert (
        api.patch("/api/settings", json={"daily_close_time": "24:60"}).status_code
        == 422
    )


@pytest.mark.at("AT-60", "AT-24")
def test_links(api):
    a = lab(api, "잠금 실험")
    post = api.send_data
    post(
        "artifacts",
        title="코드",
        kind="code",
        content_text="lock_fixture",
        practice_id=a["id"],
    )
    post("day/close")
    assert api.get("/api/today").json()["til"]["revision"] == 1
    c = api.get("/api/concepts/cs.process_thread").json()
    assert c["til_dates"] == [dict(local_date=today())]
    for k, q in (("practice", "잠금"), ("artifact", "LOCK_FIXTURE"), ("til", "잠금")):
        assert api.get("/api/search", params={"types": k, "q": q}).json()["groups"][k]
    api.patch("/api/practice/" + a["id"], json=dict(title="고친 실험"))
    assert api.get("/api/today").json()["til"]["stale"]


@pytest.mark.at("AT-30", "AT-60")
def test_no_mock_evidence(api, monkeypatch):
    monkeypatch.setenv("ASL_PROVIDER", "mock")
    post = api.send_data
    s = post("sessions", mode="free")
    post(
        "sessions/" + s["id"] + "/turns",
        expected_row_version=1,
        body="모의전용질문 화면에서만 확인할 수 있는 기록입니다.",
    )
    assert post("day/close")["result"] == "no_content"
    assert not api.get("/api/search", params={"q": "모의전용질문"}).json()["items"]
    assert (
        api.post(
            "/api/practice",
            json=dict(session_id=s["id"], title="혼합 방지", kind="lab"),
        ).status_code
        == 404
    )
