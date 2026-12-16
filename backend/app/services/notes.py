from backend.app.db.cards import create_card
from backend.app.db.store import digest, now, transaction, uid
from backend.app.services import assessment, sessions
from backend.app.services.base import day, visible


def revisions(db, cid, mock=False):
    return db.rows(
        "select * from concept_note_revisions where concept_id=? and (generator='mock')=? order by revision desc",
        cid,
        mock,
    )


def refs(db, id):
    return db.rows("select * from derived_evidence where doc_id=?", id)


def notes(cid):
    with transaction() as db:
        visible(db, "concepts", cid)
        from backend.app.services.changes import enrich

        rows = enrich(db, revisions(db, cid))
        return dict(
            current=next((r for r in rows if r["status"] == "accepted"), None),
            revisions=rows,
        )


def link(db, kind, id, evidence):
    for key, ref in evidence:
        db.put("derived_evidence", doc_type=kind, doc_id=id, ref_type=key, ref_id=ref)


def section(title, lines):
    return "\n\n## " + title + "\n" + "\n".join(lines) if lines else ""


def compose(db, s, c, transcript, attempts, sources):
    evidence = {("session", s["id"])}
    evidence.update(("message", m["id"]) for m in transcript)
    evidence.update(("source", r["id"]) for r in sources)
    date = day(now(), db.settings()["timezone"])
    title = date + "  " + (c["title_ko"] if c else "자유 질문")
    if s["is_mock"]:
        title = "모의(Mock) " + title
    learner = [f"“{m['body']}”" for m in transcript if m["role"] == "user"]
    explanations = [
        m["body"]
        for m in transcript
        if m["role"] == "assistant"
        and m["status"] == "complete"
        and m["kind"] != "question"
    ]
    open_questions = [
        m["body"]
        for m in transcript
        if m["kind"] == "chat"
        and m["role"] == "user"
        and m["body"].rstrip().endswith("?")
    ]
    pending = sessions.pending(db, s["id"])
    if pending:
        open_questions.append(pending["body"])
    assessments = []
    best = []
    corrections = []
    for a in attempts:
        evidence.add(("attempt", a["id"]))
        label = {
            "pending": "평가 대기",
            "declined": "평가 보류",
            "failed": "평가 실패",
        }.get(a["evaluation_state"])
        if a["evaluations"]:
            e = a["evaluations"][-1]
            evidence.add(("evaluation", e["id"]))
            label = (
                {
                    "self": "자기평가 ",
                    "correction": "직접 정정 ",
                    "bridge_model": "Bridge 검토 필요 ",
                    "native_model": "모델 검토 필요 ",
                }.get(e["evaluator_kind"], "모의 평가 ")
            ) + {
                "correct": "충족",
                "partial": "일부 충족",
                "incorrect": "미충족",
                "unassessed": "판단 어려움",
            }[e["verdict"]]
            if (
                e["verdict"] == "correct"
                and a["assistance"] == "none"
                and not a["is_mock"]
                and not e.get("needs_confirmation")
                and a["task_type"] == "explanation"
            ):
                best.append(f"{date}  “{a['answer_text']}” ({label})")
            if e["feedback_ko"]:
                corrections.append(e["feedback_ko"])
        assessments.append(
            f"{a['prompt_ko']}\n“{a['answer_text']}”  {label}"
            + (" · 도움 받음" if a["assistance"] != "none" else "")
        )
    labs = db.rows(
        "select id,title,verification from practice_records where session_id=? and not is_mock",
        s["id"],
    )
    evidence.update(("practice", r["id"]) for r in labs)
    common = (
        section(
            "실습",
            [
                r["title"]
                + (
                    " (사용자 제출)"
                    if r["verification"] == "user_submitted"
                    else " (사용자 보고)"
                )
                for r in labs
            ],
        )
        + section("답변과 평가", assessments)
        + section("피드백", corrections)
        + section("남은 질문", open_questions)
        + section("참고 자료", [r["title"] + " (링크만)" for r in sources])
    )
    summary = (
        "# "
        + title
        + section("학습 자료와 설명", explanations)
        + section("내가 쓴 내용", learner)
        + common
    )
    note = (
        "## "
        + title
        + section("개념과 작동 원리", explanations)
        + section("독립 설명", best[-1:] or ["아직 독립 설명 없음"])
        + common
    )
    return summary, note, evidence


def finish_tx(db, sid, b, result=None):
    s = visible(db, "study_sessions", sid, True)
    if s["status"] == "completed":
        return stored(db, sid)
    sessions.editable(db, sid, b, ("active", "paused"))
    cid = s["primary_concept_id"]
    generator = "mock" if s["is_mock"] else "template"
    sources = db.rows(
        "select * from sources where id in (select source_id from concept_sources where concept_id=? union select source_id from session_sources where session_id=?)",
        cid,
        sid,
    )
    attempts = [
        assessment.detail(db, r["id"], True)
        for r in db.rows(
            "select id from attempts where session_id=? order by created_at", sid
        )
    ]
    summary, note, evidence = compose(
        db,
        s,
        db.get("concepts", cid),
        sessions.messages(db, sid),
        attempts,
        sources,
    )
    signature = digest([sorted(map(list, evidence)), s["row_version"]])
    id = db.put(
        "session_summaries",
        id=uid("sum"),
        session_id=sid,
        revision=1,
        status="accepted",
        generator=generator if result or not s["is_mock"] else "template",
        markdown=(result["markdown"] + "\n\n" if result else "") + summary,
        input_hash=signature,
    )
    link(db, "session_summary", id, evidence)
    notes = []
    cards = []
    if cid:
        prev = next(
            (r for r in revisions(db, cid, s["is_mock"]) if r["status"] == "accepted"),
            None,
        )
        if prev:
            note = prev["markdown"] + "\n\n" + note
            evidence.update((r["ref_type"], r["ref_id"]) for r in refs(db, prev["id"]))
        n = db.one(
            "select coalesce(max(revision),0)+1 n from concept_note_revisions where concept_id=?",
            cid,
        )["n"]
        auto = not prev or prev["generator"] != "user"
        nid = db.put(
            "concept_note_revisions",
            id=uid("cnr"),
            concept_id=cid,
            revision=n,
            base_revision=prev["revision"] if prev else None,
            status="accepted" if auto else "proposed",
            decided_at=now() if auto else None,
            generator=generator,
            markdown=note,
            input_hash=digest([sorted(map(list, evidence)), n]),
        )
        link(db, "concept_note", nid, evidence)
        notes.append(db.get("concept_note_revisions", nid))
        if not s["is_mock"]:
            for q in sessions.questions(db, cid):
                if q["review_default"]:
                    card = create_card(db, q)
                    if card:
                        cards.append(card)
    db.update(
        "study_sessions",
        sid,
        status="completed",
        ended_at=now(),
        finish_input_hash=signature,
    )
    return dict(summary=db.get("session_summaries", id), notes=notes, cards=cards)


def finish(sid, data):
    from backend.app.services.base import prepared, require, version

    def prepare():
        with transaction() as db:
            s = visible(db, "study_sessions", sid, True)
            if s["status"] == "completed":
                return
            version(s, data)
            require(
                (sessions.latest(db, sid) or {}).get("status") not in sessions.OPEN,
                "in_progress",
            )
            pending = db.rows(
                "select id from attempts where session_id=? and is_mock and evaluation_state='pending'",
                sid,
            )
        from backend.app.services import calls, gate

        if not s["is_mock"]:
            return
        if s["mode"] == "interview":
            for a in pending:
                with transaction() as db:
                    if gate.paused(db):
                        return
                assessment.evaluate(a["id"])
        with transaction() as db:
            if gate.paused(db):
                return
            payload = dict(
                concept_ids=[
                    r["concept_id"]
                    for r in db.rows(
                        "select concept_id from session_concepts where session_id=?",
                        sid,
                    )
                ],
                messages=[m["body"] for m in sessions.messages(db, sid)],
            )
        try:
            return calls.structured(
                "summarize_session", sid, payload, data.get("summary_fixture")
            )[0]
        except calls.Failure:
            return None

    return prepared(
        "finish",
        sid,
        data,
        prepare,
        lambda db, result: finish_tx(db, sid, data, result),
    )


def stored(db, sid):
    import json

    return json.loads(
        db.one(
            "select response_json from request_log where scope in ('finish','intake_commit') and json_extract(response_json,'$.summary.session_id')=?",
            sid,
        )["response_json"]
    )
