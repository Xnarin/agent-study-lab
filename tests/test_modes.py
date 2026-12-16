import pytest
from test_evidence import assess


@pytest.mark.at("AT-03", "AT-64")
def test_modes(api):
    post = api.send_data
    for mode, cid in [
        ("practice", "cs.async_concurrency"),
        ("learn", "cs.process_thread"),
        ("deep_dive", "cs.process_thread"),
    ]:
        s = post("sessions", concept_id=cid, mode=mode, familiar=True)
        path = "sessions/" + s["id"]
        if mode == "deep_dive":
            assert not api.get("/api/" + path).json()["pending"]
            assert (
                post(path + "/turns", body="내 경험", expected_row_version=1)[
                    "attempt_id"
                ]
                is None
            )
            continue
        if mode == "learn":
            assert api.get("/api/" + path).json()["offer_check"]
            post(path + "/actions", action="present_question", expected_row_version=1)
        m = api.get("/api/" + path).json()["pending"]
        body = "raise RuntimeError('텍스트')"
        a = post(
            path + "/turns",
            answer_to_question_id=m["question_id"],
            body=body,
            expected_row_version=2 if mode == "learn" else 1,
        )
        attempt = api.get("/api/attempts/" + a["attempt_id"]).json()
        assert attempt["answer_text"] == body and attempt["assistance"] == "none"
        if mode == "learn":
            assert assess(api, attempt, ["correct"] * 2)["offer_skip"]
        else:
            assert "성공 조건" in m["body"]
