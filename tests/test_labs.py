import pytest

CID = "cs.process_thread"


@pytest.mark.at("AT-11", "AT-42", "AT-82")
def test_labs(api):
    post = api.send_data
    lab = post(
        "practice",
        title="실패",
        kind="lab",
        actual_ko="예상과 달랐음",
        outcome="mismatched",
        concept_ids=[CID],
    )
    assert (
        lab["verification"] == "user_reported" and lab["actual_ko"] == "예상과 달랐음"
    )
    assert (
        api.post(
            "/api/practice",
            json=dict(kind="lab", title="x", verification="app_verified"),
        ).status_code
        == 422
    )
    coding = post(
        "practice",
        title="다시 풀기",
        kind="coding",
        platform="연습",
        problem_url="https://example.org",
        judge_result="wrong_answer",
        reflection_ko="공유 자원 누락",
        concept_ids=[CID],
    )
    post(
        "artifacts",
        practice_id=coding["id"],
        kind="solution",
        title="풀이",
        content_text="print(1)",
    )
    assert (
        api.get("/api/practice?kind=coding").json()["items"][0]["verification"]
        == "user_submitted"
    )
    c = api.get("/api/concepts/" + CID).json()
    assert len(c["labs"]) == 2 and c["artifacts"]
    args = dict(
        practice_id=coding["id"],
        concept_id=CID,
        objective_id=c["objectives"][0]["id"],
        prompt_ko="빠진 자원은?",
    )
    assert api.post("/api/questions", json=args).status_code == 422
    q = post("questions", confirmed=True, **args)
    assert q["origin"] == "user" and q["card_eligible"] and q["card_id"]
    assert api.delete("/api/practice/" + lab["id"] + "?confirm=true").is_success


@pytest.mark.at("AT-42", "AT-58")
def test_file(api):
    post = api.send_data
    project = post("projects", name="실습")

    def send(name, content=b"text", mime="text/plain"):
        return api.post(
            "/api/artifacts",
            files={"file": (name, content, mime)},
            data=dict(kind="project_doc", title="문서", project_id=project["id"]),
        )

    for name in (
        "../x",
        "C:/a",
        "id_rsa",
        ".env.local",
        "a.DB",
        "test.lnk",
        "x.key",
        "credentials.json",
        "backup.sqlite3",
    ):
        assert send(name).status_code == 422
    assert send("x", mime="inode/symlink").status_code == 422
    assert send("x", b"a" * 1000001).status_code == 422
    assert api.post("/api/artifacts", json={"path": "symlink"}).status_code == 422
    r = send("README.md")
    assert r.is_success, r.text
    a = r.json()
    assert a["verification"] == "user_submitted" and not a["include_in_export"]
    s = post(
        "sessions",
        mode="deep_dive",
        project_id=project["id"],
        artifact_ids=[a["id"]],
        concept_id=CID,
    )
    detail = api.get("/api/sessions/" + s["id"]).json()
    assert (
        detail["project"]["user_role_ko"] is None
        and detail["artifacts"][0]["id"] == a["id"]
    )
