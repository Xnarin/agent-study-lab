import json

from backend.app.db.store import encode, now, transaction, uid
from backend.app.domain.evidence import assistance, parse, timing, validate
from backend.app.providers.mock import Failure
from backend.app.services import calls
from backend.app.services.base import day, mutate, require, valid, visible


def attempt(db, s, mid, qid, body, presentation, transcript):
    before = [m for m in transcript if m["ordinal"] < presentation["ordinal"]]
    after = [m for m in transcript if m["ordinal"] > presentation["ordinal"]]
    explained = any(
        m["role"] == "assistant"
        and m["kind"] in ("reference", "chat")
        and m["status"] == "complete"
        for m in before
    )
    events = []
    for m in after:
        if m["kind"] in ("hint", "reveal"):
            events.append(m["kind"])
        if m["kind"] == "notice" and m["question_id"]:
            events.append("disclose_help")
        if m["role"] == "assistant" and m["status"] == "complete":
            events.append("assistant")
    prior = db.one(
        "select min(ended_at) t from study_sessions join session_concepts on session_id=id where status='completed' and not is_mock and concept_id=?",
        s["primary_concept_id"],
    )["t"]
    tz = db.settings()["timezone"]
    earlier = prior and day(prior, tz) < day(now(), tz)
    from backend.app.db.cards import create_card

    if not s["is_mock"]:
        create_card(db, db.get("questions", qid))
    return db.put(
        "attempts",
        id=uid("att"),
        session_id=s["id"],
        message_id=mid,
        question_id=qid,
        answer_text=body,
        origin="mock" if s["is_mock"] else "app",
        assistance=assistance(events),
        assistance_reason=", ".join(events) or None,
        timing=timing(False, explained, earlier),
        evaluation_state="pending",
        is_mock=s["is_mock"],
    )


def detail(db, aid, mock=False):
    a = visible(db, "attempts", aid, mock)
    q = db.get("questions", a["question_id"])
    evaluations = db.rows(
        "select * from evaluations where attempt_id=? order by created_at", aid
    )
    for e in evaluations:
        e["needs_confirmation"] = (
            e["evaluator_kind"] in ("bridge_model", "native_model")
            and not db.settings()["model_verdicts_trusted"]
        )
        e["objectives"] = db.rows(
            "select * from evaluation_objectives where evaluation_id=?", e["id"]
        )
    return dict(
        **a,
        evaluations=evaluations,
        task_type=q["task_type"],
        transfer=q["transfer"],
        rubric=json.loads(q["rubric_json"]),
        expected_answer_ko=q["expected_answer_ko"],
        prompt_ko=q["prompt_ko"],
    )


def get(aid, mock):
    with transaction() as db:
        a = visible(db, "attempts", aid, mock)
        if a["session_id"]:
            s = db.get("study_sessions", a["session_id"])
            if s["mode"] == "interview" and s["status"] != "completed":
                return a
        return detail(db, aid, mock)


def inputs(db, a):
    q = db.get("questions", a["question_id"])
    objectives = db.rows(
        "select o.* from concept_objectives o join question_objectives on objective_id=o.id where question_id=?",
        q["id"],
    )
    known = [
        r["id"]
        for r in db.rows(
            "select id from misconceptions where concept_id=?", q["concept_id"]
        )
    ]
    return dict(
        prompt=q["prompt_ko"],
        rubric=json.loads(q["rubric_json"]),
        objectives=objectives,
        known=known,
        answer=a["answer_text"],
    )


def record(db, a, raw, kind, call_id=None, reason=None, supersedes=None):
    data = inputs(db, a)
    result = parse(raw)
    overall, rows = validate(
        result,
        a["answer_text"],
        {o["id"]: o["required"] for o in data["objectives"]},
        set(data["known"]),
    )
    eid = db.put(
        "evaluations",
        id=uid("evl"),
        attempt_id=a["id"],
        evaluator_kind=kind,
        verdict=overall,
        misconception_ids_json=encode(result.misconception_ids),
        new_misconception_ko=result.new_misconception_ko,
        feedback_ko=result.feedback_ko,
        ai_call_id=call_id,
        reason=reason,
        supersedes_id=supersedes,
        prompt_version=calls.VERSION if kind == "mock" else None,
        rubric_question_id=a["question_id"],
        is_mock=a["is_mock"],
    )
    for r in rows:
        db.put("evaluation_objectives", evaluation_id=eid, **r)
    db.update("attempts", a["id"], evaluation_state="evaluated")


def evaluate(aid, fixture=None):
    with transaction() as db:
        a = db.get("attempts", aid)
        data = inputs(db, a)
    try:
        raw, call_id = calls.structured("evaluate", aid, data, fixture)
        with transaction(True) as db:
            if db.get("attempts", aid)["evaluation_state"] == "pending":
                record(db, a, raw, "mock", call_id)
    except ValueError, Failure:
        with transaction(True) as db:
            if db.get("attempts", aid)["evaluation_state"] == "pending":
                db.update("attempts", aid, evaluation_state="failed")


def writable(db, aid):
    a = visible(db, "attempts", aid, True)
    if a["session_id"]:
        require(db.get("study_sessions", a["session_id"])["status"] != "completed")
    return a


def assess(aid, data):
    def apply(db, b):
        a = writable(db, aid)
        rows = b.get("objectives")
        valid(
            isinstance(rows, list)
            and all(
                isinstance(r, dict) and set(r) == {"objective_id", "verdict"}
                for r in rows
            )
        )
        try:
            record(db, a, dict(schema_version=1, objectives=rows), "self")
        except ValueError:
            valid(False)
        result = detail(db, aid, True)
        if (
            a["session_id"]
            and a["assistance"] == "none"
            and result["evaluations"][-1]["verdict"] == "correct"
            and db.get("study_sessions", a["session_id"])["mode"] == "learn"
        ):
            from backend.app.services.sessions import add

            result["offer_skip"] = True
            add(
                db,
                a["session_id"],
                "notice",
                "자기평가를 기록했습니다. 기초 설명을 건너뛰고 다음 문제로 넘어갈 수 있어요.",
            )
        return result

    return mutate("self_assessment", aid, data, apply)


def decline(aid):
    with transaction(True) as db:
        require(writable(db, aid)["evaluation_state"] == "pending")
        db.update("attempts", aid, evaluation_state="declined")
        return detail(db, aid, True)
