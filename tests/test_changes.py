import uuid

import pytest
from test_evidence import answer, assess


def finish(api):
    a = assess(api, answer(api), ["correct"] * 2)
    return a, api.send_data(
        "sessions/" + a["session_id"] + "/finish", expected_row_version=2
    )


@pytest.mark.at("AT-10", "AT-51", "AT-70")
def test_edit(api, db):
    a, r = finish(api)
    uri = "/api/notes/concepts/cs.process_thread"
    e = a["evaluations"][0]
    result = api.send_data(
        "attempts/" + a["id"] + "/corrections",
        reason="다시 확인",
        objectives=[
            dict(objective_id=o["objective_id"], verdict="incorrect")
            for o in e["objectives"]
        ],
    )
    assert (
        len(result["evaluations"]) == 2
        and result["evaluations"][-1]["supersedes_id"] == e["id"]
    )
    assert api.get(uri).json()["current"]["stale"]
    assert (
        api.get("/api/concepts/cs.process_thread").json()["evidence"]["level"] == "L0"
    )
    assert api.patch(
        uri,
        json=dict(request_id=str(uuid.uuid4()), markdown="내 노트", base_revision=1),
    ).is_success
    for decision in ("reject", "accept"):
        _, result = finish(api)
        note = result["notes"][0]
        assert (
            note["status"] == "proposed" and api.get(uri).json()["revisions"][0]["diff"]
        )
        assert api.post(
            uri + "/revisions/" + str(note["revision"]) + "/" + decision
        ).is_success
    url = "/api/sessions/" + a["session_id"] + "?expected_row_version=3"
    assert api.delete(url).status_code == 422
    assert api.delete(url + "&confirm=true").is_success
    assert api.get("/api/attempts/" + a["id"]).status_code == 404
    with db() as d:
        assert d.rows("select * from review_cards") and not d.rows(
            "pragma foreign_key_check"
        )
        assert not d.rows(
            "select id from session_messages where session_id=?", a["session_id"]
        )


@pytest.mark.at("AT-25")
def test_source_change(api):
    _, r = finish(api)
    path = "/api/sources/src.ostep"
    assert api.patch(path, json={"title": "수정한 출처"}).is_success
    from backend.app.db.seed import seed

    seed()
    query = dict(q="수정한 출처", types="source")
    assert api.get("/api/search", params=query).json()["items"]
    c = api.get("/api/concepts/cs.process_thread").json()
    assert c["notes"][0]["stale"] and any(card["needs_review"] for card in c["cards"])
    assert api.delete(path + "?confirm=true").is_success
    assert api.get(path).status_code == 404
    assert not api.get("/api/search", params=query).json()["items"]
