import uuid

import pytest

from backend.app.db.store import now
from backend.app.services.base import day


def today():
    return day(now(), "Asia/Seoul")


def lab(api, title="실험 기록"):
    return api.send_data(
        "practice",
        kind="lab",
        title=title,
        outcome="inconclusive",
        concept_ids=["cs.process_thread"],
    )


def edit(api, d, revision, **fields):
    r = api.patch(
        "/api/til/" + d,
        json=dict(request_id=str(uuid.uuid4()), base_revision=revision, **fields),
    )
    assert r.is_success, r.text
    return r.json()["revision"]


@pytest.mark.at("AT-29", "AT-30")
def test_dates(api, db):
    post = api.send_data
    assert post("day/close")["result"] == "no_content"
    ids = []
    for n in range(2):
        s = post("sessions", mode="free")
        for i in range(2 - n):
            r = post(
                "sessions/" + s["id"] + "/turns",
                body="날짜가 바뀌면 어떤 학습 기록에 들어가나요?",
                expected_row_version=i + 1,
            )
            ids.append(r["message"]["id"])
    with db(True) as d:
        for i, mid in enumerate(ids):
            d.update(
                "session_messages",
                mid,
                created_at="2025-01-02T"
                + ("15:01" if i == 1 else "14:59")
                + ":00+00:00",
            )
    for n in [2, 3]:
        date = "2025-01-0" + str(n)
        assert post("til/" + date + "/prepare")["revision"]["revision"] == 1
        r = api.get("/api/til/" + date).json()["current"]
        assert {x["ref_id"] for x in r["evidence"]} & set(ids) == (
            {ids[1]} if n == 3 else {ids[0], ids[2]}
        )
    assert len(api.get("/api/til").json()["items"]) == 2


@pytest.mark.at("AT-31", "AT-32")
def test_revisions(api):
    from backend.app.services.sessions import startup

    d = today()
    path = "/api/til/" + d
    post = api.send_data
    lab(api)
    v = post("day/close")["revision"]
    assert "사용자 보고" in v["markdown"]
    startup()
    assert post("day/close")["revision"] == v
    user = edit(api, d, 1, markdown="# 직접 작성한 기록")
    assert post("day/close")["revision"] == user
    a = lab(api, "비공개 실험")
    proposal = post("day/close")["revision"]
    assert (
        proposal["status"] == "proposed" and post("day/close")["revision"] == proposal
    )
    detail = api.get(path).json()
    assert detail["current"]["id"] == user["id"] and detail["revisions"][0]["diff"]
    assert api.post(path + "/revisions/3/accept").is_success
    assert "비공개 실험" not in edit(api, d, 3, exclusions=[a["id"]])["markdown"]
    text = "원래 대화 내용은 내보내기 파일로 복사되지 않아야 해요."
    s = post("sessions", mode="free")
    post(
        "sessions/" + s["id"] + "/turns",
        body=text + " password=fixture_only",
        expected_row_version=1,
    )
    v = post("day/close")["revision"]
    assert text not in v["markdown"] and "fixture_only" not in v["markdown"]
    edit(api, d, 4, markdown="# 내 기록\n" + text + " " + a["id"])
    assert {"원문 인용", "근거에 민감정보 포함", "제외된 기록"} <= set(
        api.get(path).json()["blocked"]
    )
    assert api.get(path + "/velog").status_code == 409
