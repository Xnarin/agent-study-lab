import uuid

import pytest
from test_evidence import answer, assess

from backend.app.db.seed import seed


@pytest.mark.at("AT-24", "AT-25", "AT-67", "AT-68")
def test_library(api):
    post = api.send_data
    cid = "cs.fixture"
    path = "/api/concepts/" + cid
    post(
        "concepts",
        id=cid,
        title_ko="테스트",
        priority="P1",
        track_id="cs",
        estimated_minutes=30,
    )
    assert api.patch(
        path, json=dict(priority_override="P0", user_aliases=["테스트%_"])
    ).is_success
    post(
        "concepts/" + cid + "/objectives",
        id=cid + ".o.test",
        description_ko="테스트",
        origin="model_proposed",
        accepted=True,
        required=True,
    )
    assert api.patch("/api/concepts/cs.memory", json={"archived": True}).is_success
    seed()
    assert api.get("/api/concepts/cs.memory").json()["archived"]
    c = api.get(path).json()
    assert len(c["objectives"]) == 2 and c["priority_override"] == "P0"
    for q in ("락", "동시성", "AsYnCio", "%_"):
        assert api.get("/api/search", params={"q": q}).json()["items"], q
    s = post("sessions", mode="free")
    post("sessions/" + s["id"] + "/turns", body="기억할 질문?", expected_row_version=1)
    assert (
        api.get("/api/search", params={"q": "기억할"}).json()["groups"]["message"][0][
            "target"
        ]
        == s["id"]
    )
    link = "/api/sessions/" + s["id"] + "/concepts/" + cid + "?expected_row_version="
    assert api.put(link + "2").is_success
    assert api.get("/api/sessions", params=dict(concept_id=cid, mode="free")).json()[
        "items"
    ]
    assert api.delete(link + "3").is_success
    assert not api.get(path).json()["sessions"]
    uri = "/api/notes/concepts/" + cid
    for i in (0, 1):
        assert api.patch(
            uri,
            json=dict(
                markdown="노트검증" + str(i),
                base_revision=i,
                request_id=str(uuid.uuid4()),
            ),
        ).is_success
    assert not api.get("/api/search", params={"q": "노트검증0"}).json()["items"]
    assert api.get("/api/search", params={"q": "노트검증1"}).json()["items"]


@pytest.mark.at("AT-65", "AT-69", "AT-66")
def test_progress(api):
    post = api.send_data
    for action, v in [(None, "correct"), ("hint", "incorrect"), (None, "unassessed")]:
        assess(api, answer(api, action=action), [v] * 2)
    p = api.get("/api/progress").json()["items"][0]
    assert (
        p["assessed"],
        p["total"],
        p["independent"],
        p["assisted"],
        p["unassessed"],
        p["incorrect"],
    ) == (2, 2, 1, 1, 1, 1)
    c = api.get("/api/concepts/cs.process_thread").json()
    card = c["cards"][0]
    path = "reviews/" + card["id"]
    post(path + "/suspend", reason="쉬기", expected_row_version=1)
    assert not api.get("/api/reviews/due").json()["items"]
    post(path + "/unsuspend", expected_row_version=2)
    assert api.get("/api/reviews/due").json()["items"]


@pytest.mark.at("AT-65", "AT-69")
def test_recurrence_and_active_key(api, db):
    from backend.app.db.store import uid

    misconception = "cs.process_thread.m.isolated_heap"
    for n in range(2):
        a = assess(api, answer(api), ["incorrect"] * 2)
        api.send_data(
            "attempts/" + a["id"] + "/corrections",
            reason="오해 확인",
            misconception_ids=[misconception],
            objectives=[
                dict(objective_id=r["objective"], verdict="incorrect")
                for r in a["rubric"]
            ],
        )
        assert api.get("/api/progress").json()["items"][0]["recurring"] == (
            [misconception] if n else []
        )
    with db(True) as d:
        card = d.one("select * from review_cards where status='active' limit 1")
        card.update(id=uid("crd"), status="suspended", suspend_reason="content_version")
        d.put("review_cards", **card)
    assert (
        api.post(
            "/api/reviews/" + card["id"] + "/unsuspend",
            json={"expected_row_version": card["row_version"]},
        ).status_code
        == 409
    )
