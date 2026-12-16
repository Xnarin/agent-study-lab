import json
import time

from backend.app.db.seed import seed
from backend.app.db.store import encode, migrate, now, transaction, uid
from backend.app.domain.prompts_v1 import DEEP
from backend.app.providers.mock import Failure
from backend.app.services import assessment, calls
from backend.app.services.base import (
    found,
    mutate,
    provider,
    require,
    valid,
    version,
    visible,
)

OPEN = ("pending", "streaming")
NOTICE = "오프라인 모드: 응답을 생성하지 않습니다. 질문은 저장되며 Bridge나 연결 후 이어갈 수 있습니다."


def startup():
    migrate()
    seed()
    with transaction(True) as db:
        db.execute(
            "update request_log set status='failed',response_json=?,updated_at=? where status='in_progress'",
            encode({"code": "interrupted", "status": 409}),
            now(),
        )
        db.execute(
            "update turn_requests set status='interrupted',error_code='interrupted',finished_at=?,updated_at=? where status in ('pending','streaming')",
            now(),
            now(),
        )


def messages(db, sid):
    return db.rows(
        "select * from session_messages where session_id=? order by ordinal", sid
    )


def add(db, sid, kind, body, role="event", qid=None, origin="app_template", **kw):
    n = db.one("select count(*) n from session_messages where session_id=?", sid)["n"]
    return db.put(
        "session_messages",
        id=uid("msg"),
        session_id=sid,
        ordinal=n + 1,
        role=role,
        kind=kind,
        body=body,
        origin=origin,
        question_id=qid,
        status=kw.pop("status", "complete"),
        **kw,
    )


def pending(db, sid):
    m = db.one(
        "select * from session_messages where session_id=? and kind in ('question','answer','mode_change') order by ordinal desc",
        sid,
    )
    return m if m and m["kind"] == "question" else None


def questions(db, cid):
    return db.rows(
        """select * from questions q where concept_id=? and is_mock=0 and content_version=(select max(content_version) from questions where question_key=q.question_key) order by card_eligible desc,review_default desc,rowid""",
        cid,
    )


def present(db, sid, cid, qid=None, mode=None):
    mode = mode or db.get("study_sessions", sid)["mode"]
    if mode == "deep_dive":
        n = sum(m["body"] in DEEP for m in messages(db, sid))
        add(db, sid, "reference", DEEP[n % len(DEEP)], "assistant")
        return
    choices = questions(db, cid)
    if mode == "practice":
        choices = [q for q in choices if q["practice"]]
        require(choices, "practice_unavailable", 422)
    valid(choices)
    count = db.one(
        "select count(*) n from session_messages where session_id=? and kind='question'",
        sid,
    )["n"]
    q = (
        found(next((x for x in choices if x["id"] == qid), None))
        if qid
        else choices[count % len(choices)]
    )
    if not q["first_presented_at"]:
        db.update("questions", q["id"], first_presented_at=now())
    db.put(
        "session_concepts",
        conflict="ignore",
        session_id=sid,
        concept_id=cid,
        link_source="question",
    )
    body = q["prompt_ko"]
    if mode == "practice":
        body += "\n성공 조건 · 예측과 실제 측정값을 실행 환경과 함께 비교해 제출하세요. 코드는 텍스트로만 저장합니다."
    add(db, sid, "question", body, "assistant", q["id"])


def enter(db, sid, cid, mode):
    valid(
        mode in ("free", "learn", "recall", "interview", "deep_dive", "practice")
        and (cid or mode == "free")
    )
    if mode in ("recall", "interview", "practice", "deep_dive"):
        present(db, sid, cid, mode=mode)
    if mode == "learn":
        c = db.get("concepts", cid)
        d = json.loads(c["detail_json"] or "{}")
        goals = [
            x["description_ko"]
            for x in db.rows(
                "select * from concept_objectives where concept_id=? and not archived order by ordinal",
                cid,
            )
        ]
        sources = [
            x["title"] + " (링크만)"
            for x in db.rows(
                "select * from sources join concept_sources on id=source_id where concept_id=?",
                cid,
            )
        ]
        body = [
            c["title_en"],
            "학습 목표\n" + "\n".join(goals),
            ("미리 알아둘 내용\n" + "\n".join(d["prior_knowledge_ko"]))
            if d.get("prior_knowledge_ko")
            else None,
            ("예시\n" + d["worked_example_ko"].strip())
            if d.get("worked_example_ko")
            else None,
            d.get("summary_ko"),
            *sources,
        ]
        add(db, sid, "reference", "\n\n".join(filter(None, body)), "assistant")


def pause(db):
    db.execute(
        "update study_sessions set status='paused',row_version=row_version+1,updated_at=? where status='active'",
        now(),
    )


def create(db, data):
    mode = data.get("mode")
    cid = data.get("concept_id")
    parent = data.get("parent_session_id")
    budget = data.get("time_budget_minutes")
    valid(budget in (None, 25, 50, 90))
    valid(cid is None or bool(cid))
    valid(parent is None or bool(parent))
    if parent:
        require(visible(db, "study_sessions", parent, True)["status"] == "completed")
    if cid:
        found(db.one("select id from concepts where id=? and not archived", cid))
    pause(db)
    kind = provider(db)
    valid(
        kind in ("offline", "mock", "bridge")
        and mode in ("learn", "free", "recall", "interview", "deep_dive", "practice")
    )
    project = data.get("project_id")
    artifacts = data.get("artifact_ids", [])
    valid(isinstance(artifacts, list) and (not artifacts or project))
    if project is not None:
        valid(isinstance(project, str) and mode == "deep_dive" and kind != "mock")
        require(not visible(db, "projects", project)["archived"])
    sid = db.put(
        "study_sessions",
        id=uid("ses"),
        mode=mode,
        status="active",
        primary_concept_id=cid,
        **({"project_id": project} if project else {}),
        parent_session_id=parent,
        time_budget_minutes=budget,
        provider_kind=kind,
        is_mock=kind == "mock",
        row_version=1,
        started_at=now(),
    )
    if cid:
        db.put(
            "session_concepts", session_id=sid, concept_id=cid, link_source="primary"
        )
    for aid in artifacts:
        valid(isinstance(aid, str))
        artifact = visible(db, "artifacts", aid)
        require(artifact["project_id"] == project and not artifact["session_id"])
        db.update("artifacts", aid, session_id=sid)
    familiar = data.get("familiar") or db.one(
        "select 1 from attempts a join questions q on question_id=q.id where q.concept_id=? and not a.is_mock limit 1",
        cid,
    )
    if mode == "learn" and cid and familiar:
        add(
            db,
            sid,
            "notice",
            "익숙한 개념이라면 이해도 확인부터 시작하거나 기초 설명을 열어 보세요.",
        )
    else:
        enter(db, sid, cid, mode)
    if kind == "bridge":
        add(
            db,
            sid,
            "notice",
            "Bridge 및 자료 가져오기에서 프롬프트를 복사하고 결과를 붙여넣으세요.",
        )
    if kind == "offline":
        add(db, sid, "notice", NOTICE)
    return db.get("study_sessions", sid)


def latest(db, sid):
    return db.one(
        "select * from turn_requests where session_id=? order by created_at desc", sid
    )


def snapshot(sid, mock=False):
    with transaction() as db:
        s = visible(db, "study_sessions", sid, mock)
        history = messages(db, sid)
        hidden = s["mode"] == "interview" and s["status"] != "completed"
        return dict(
            **s,
            offer_check=any(m["body"].startswith("익숙한 개념") for m in history)
            and not any(m["kind"] == "reference" for m in history),
            practice_available=any(
                q["practice"] for q in questions(db, s["primary_concept_id"])
            ),
            links=db.rows(
                "select c.title_ko,c.id from concepts c join session_concepts sc on c.id=sc.concept_id where sc.session_id=?",
                sid,
            ),
            project=db.get("projects", s["project_id"]),
            artifacts=db.rows(
                "select id,title,kind from artifacts where session_id=?", sid
            ),
            messages=history,
            attempts=[
                assessment.detail(db, r["id"], mock)
                if not hidden
                else db.get("attempts", r["id"])
                for r in db.rows(
                    "select id from attempts where session_id=? order by created_at",
                    sid,
                )
            ],
            pending=pending(db, sid),
            turn=latest(db, sid),
            summary=db.one(
                "select *, exists(select 1 from derived_evidence where doc_id=session_summaries.id and invalidated_at is not null) stale from session_summaries where session_id=? order by revision desc",
                sid,
            ),
        )


def editable(db, sid, data, allowed=("active",)):
    s = visible(db, "study_sessions", sid, True)
    version(s, data)
    require(s["status"] in allowed)
    require((latest(db, sid) or {}).get("status") not in OPEN, "in_progress")
    db.update("study_sessions", sid, row_version=s["row_version"] + 1)
    return s


def action(sid, data):
    def apply(db, b):
        a = b.get("action")
        s = editable(db, sid, b, ("paused",) if a == "resume" else ("active",))
        cid = s["primary_concept_id"]
        if a == "resume":
            pause(db)
            db.update("study_sessions", sid, status="active")
        elif a == "pause":
            db.update("study_sessions", sid, status="paused")
        elif a == "change_mode":
            mode = b.get("mode")
            add(db, sid, "mode_change", str(mode))
            enter(db, sid, cid, mode)
            db.update("study_sessions", sid, mode=mode)
        elif a == "present_question":
            present(db, sid, cid, b.get("question_id"))
        else:
            valid(a in ("hint", "reveal", "disclose_help"))
            m = pending(db, sid)
            require(m)
            q = db.get("questions", m["question_id"])
            hints = [
                idea for r in json.loads(q["rubric_json"]) for idea in r["expected"]
            ]
            n = sum(
                x["kind"] == "hint" and x["ordinal"] > m["ordinal"]
                for x in messages(db, sid)
            )
            text = {
                "hint": hints[min(n, len(hints) - 1)],
                "reveal": q["expected_answer_ko"],
                "disclose_help": "다른 자료를 봤어요",
            }[a]
            add(db, sid, "notice" if a == "disclose_help" else a, text, qid=q["id"])
        return db.get("study_sessions", sid)

    return mutate("action", sid, data, apply)


def lookup(db, sid, rid):
    return found(
        db.one(
            "select * from turn_requests where session_id=? and request_id=?", sid, rid
        )
    )


def submit(sid, data, tasks, retry=None):
    def apply(db, b):
        s = editable(db, sid, b)
        number = 1
        aid = None
        if retry:
            old = lookup(db, sid, retry)
            require(
                old["status"] in ("failed", "interrupted") and old == latest(db, sid)
            )
            mid = old["user_message_id"]
            number = old["attempt_no"] + 1
        else:
            body = b.get("body")
            valid(isinstance(body, str) and body.strip() and len(body) <= 20000)
            qid = b.get("answer_to_question_id")
            m = pending(db, sid)
            require(qid is None or (m and qid == m["question_id"]))
            mid = add(
                db, sid, "answer" if qid else "chat", body, "user", qid, "app_user"
            )
            if qid:
                aid = assessment.attempt(db, s, mid, qid, body, m, messages(db, sid))
        rid = b["request_id"]
        tid = None
        from backend.app.services.gate import paused

        if s["is_mock"] and paused(db) and b.get("continue_once") is not True:
            add(
                db,
                sid,
                "notice",
                "일일 한도로 자동 호출을 멈췄습니다. 입력은 저장했습니다.",
            )
        elif s["is_mock"]:
            tid = db.put(
                "turn_requests",
                id=uid("trn"),
                session_id=sid,
                request_id=rid,
                user_message_id=mid,
                attempt_no=number,
                status="pending",
                started_at=now(),
                provider_kind="mock",
            )
            tasks.add_task(
                stream_reply,
                sid,
                tid,
                rid,
                b.get("fixture"),
                aid if s["mode"] != "interview" else None,
                b.get("evaluation_fixture"),
            )

        return dict(
            attempt_id=aid,
            request_id=rid,
            message=db.get("session_messages", mid),
            turn=db.get("turn_requests", tid),
        )

    return mutate("turn", [sid, retry], data, apply)


def stream_reply(sid, tid, rid, fixture, aid, evaluation_fixture):
    with transaction() as db:
        context = "\n".join(m["body"] for m in messages(db, sid)[-20:])[-12000:]
    body = ""
    mid = None
    error = None
    try:
        for chunk in calls.stream(tid, rid, context, fixture):
            body += chunk
            with transaction(True) as db:
                if db.get("turn_requests", tid)["status"] not in OPEN:
                    return
                if not mid:
                    mid = add(
                        db,
                        sid,
                        "chat",
                        body,
                        "assistant",
                        origin="mock",
                        turn_request_id=tid,
                        status="incomplete",
                    )
                    db.update(
                        "turn_requests",
                        tid,
                        status="streaming",
                        assistant_message_id=mid,
                    )
                else:
                    db.update("session_messages", mid, body=body)
        if aid and body.strip():
            from backend.app.services.gate import paused

            with transaction() as db:
                skip = paused(db)
            if not skip:
                assessment.evaluate(aid, evaluation_fixture)
        if not body.strip():
            raise Failure("invalid_output")
    except Failure as exc:
        error = str(exc)
    with transaction(True) as db:
        if db.get("turn_requests", tid)["status"] not in OPEN:
            return
        if not error:
            db.update("session_messages", mid, status="complete")
        db.update(
            "turn_requests",
            tid,
            status="interrupted"
            if error == "interrupted"
            else "failed"
            if error
            else "completed",
            error_code=error,
            finished_at=now(),
        )


def status(sid, rid, mock):
    with transaction() as db:
        visible(db, "study_sessions", sid, mock)
        t = lookup(db, sid, rid)
        return dict(**t, message=db.get("session_messages", t["assistant_message_id"]))


def events(sid, rid, mock):
    pos = 0
    while True:
        t = status(sid, rid, mock)
        body = (t["message"] or {}).get("body", "")
        if len(body) > pos:
            yield "event: delta\ndata: " + encode(body[pos:]) + "\n\n"
            pos = len(body)
        if t["status"] not in OPEN:
            yield (
                "event: "
                + ("done" if t["status"] == "completed" else "error")
                + "\ndata: "
                + encode(t)
                + "\n\n"
            )
            return
        time.sleep(0.03)
