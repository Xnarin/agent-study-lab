import pytest

from backend.app.domain.evidence import assistance, derive, timing


@pytest.mark.at("AT-62")
def test_rules():
    assert [timing(*x) for x in [(1, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)]] == [
        "delayed",
        "immediate",
        "delayed",
        "unspecified",
    ]
    assert [
        assistance(e)
        for e in [
            [],
            ["assistant"],
            ["hint"],
            ["hint", "reveal"],
            ["solution"],
            ["disclose_help"],
        ]
    ] == ["none", "hint", "hint", "answer_seen", "answer_seen", "answer_seen"]
    assert (
        assistance([], skip=True) == "answer_seen"
        and assistance([], imported=True) == "unknown"
    )


def answer(api, cid="cs.process_thread", action=None, **extra):
    s = api.send_data("sessions", mode="recall", concept_id=cid)
    path = "sessions/" + s["id"]
    if action:
        api.send_data(path + "/actions", action=action, expected_row_version=1)
    q = api.get("/api/" + path + "?include_mock=true").json()["pending"]
    r = api.send_data(
        path + "/turns",
        body="async는 병렬 실행이다",
        answer_to_question_id=q["question_id"],
        expected_row_version=1 + bool(action),
        **extra,
    )
    return api.get("/api/attempts/" + r["attempt_id"] + "?include_mock=true").json()


def assess(api, a, values):
    return api.send_data(
        "attempts/" + a["id"] + "/self-assessment",
        objectives=[
            dict(objective_id=r["objective"], verdict=v)
            for r, v in zip(a["rubric"], values)
        ],
    )


@pytest.mark.at("AT-06", "AT-08", "AT-18", "AT-47")
def test_coverage(api):
    for action, expected in [("hint", "hint"), ("reveal", "answer_seen")]:
        a = assess(api, answer(api, action=action), ["correct"] * 2)
        ids = {r["objective"] for r in a["rubric"]}
        assert a["assistance"] == expected and not derive(ids, [a])["covered"]
    a = assess(api, answer(api), ["correct", "unassessed"])
    first = derive(ids, [a])
    assert (
        first["level"] == "L1" and len(first["covered"]) == 1 and not first["failures"]
    )
    good = assess(api, answer(api), ["correct"] * 2)
    assert good["evaluations"][0]["evaluator_kind"] == "self"
    bad = assess(api, answer(api), ["incorrect"] * 2)
    result = derive(ids, [good, bad])
    assert result["needs_review"] and result["level"] == "L2"


@pytest.mark.at("AT-05", "AT-09")
def test_mock_verdict(api, monkeypatch):
    monkeypatch.setenv("ASL_PROVIDER", "mock")
    for f in (None, "bad_quote", "bad_id", "invalid"):
        a = answer(api, "cs.async_concurrency", evaluation_fixture=f)
        assert a["answer_text"] and a["is_mock"]
        if f:
            assert not a["evaluations"] and a["evaluation_state"] == "failed"
        else:
            e = a["evaluations"][0]
            assert (
                e["verdict"] == "incorrect"
                and "concurrency_equals_parallelism" in e["misconception_ids_json"]
            )
            assert derive(set(), [a])["level"] == "L0"
