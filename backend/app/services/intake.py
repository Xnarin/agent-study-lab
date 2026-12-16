import hashlib
import json

from pydantic import AnyHttpUrl, TypeAdapter

from backend.app.db.cards import create_card
from backend.app.db.store import digest, encode, now, transaction, uid
from backend.app.domain.evidence import parse, validate
from backend.app.domain.prompts_v1 import DEEP, TUTOR, VERSION, clean
from backend.app.services import assessment, notes, sessions
from backend.app.services.base import (
    Problem,
    found,
    mutate,
    page,
    require,
    valid,
    visible,
)


def packet(data):
    sid = data.get("session_id")

    def apply(db, b):
        s = visible(db, "study_sessions", sid, True)
        old = db.one("select * from bridge_packets where session_id=?", sid)
        if old:
            return old
        cid = s["primary_concept_id"]
        concept = db.get("concepts", cid) or {}
        qs = sessions.questions(db, cid)
        goals = [
            o["description_ko"]
            for o in db.rows(
                "select * from concept_objectives where concept_id=? and not archived",
                cid,
            )
        ]
        pid = uid("brg")
        context = dict(
            mode=s["mode"],
            experience_prompts=DEEP if s["mode"] == "deep_dive" else [],
            concept=concept.get("title_ko"),
            objectives=goals,
            objective_ids=[
                x["id"]
                for x in db.rows(
                    "select id from concept_objectives where concept_id=? and not archived",
                    cid,
                )
            ],
            prior=json.loads(concept.get("detail_json") or "{}").get(
                "prior_knowledge_ko", []
            ),
            questions=[dict(question_id=q["id"], prompt=q["prompt_ko"]) for q in qs],
        )
        schema = dict(
            schema_version=1,
            bridge_id=pid,
            messages=[dict(role="user", text="…"), dict(role="assistant", text="…")],
            attempts=[dict(question_id="…", answer="…", help_before_answer="unknown")],
            evaluations=[],
            summary="",
            unresolved_questions=[],
            omissions="",
        )
        text = (
            TUTOR
            + "\n학습 데이터\n"
            + encode(clean(context))
            + "\n종료 시 JSON 하나만 내보내세요. 메시지와 학습자 답변은 원문 그대로 인용하고 누락은 omissions에 명시하세요. 제시된 ID만 사용하고 평가 근거가 없으면 evaluations를 비워 두세요. 평가 후보는 question_id와 objectives 배열(objective_id, verdict, quote, reason_ko)을 사용하세요.\n"
            + encode(schema)
        )
        db.put(
            "bridge_packets",
            id=pid,
            session_id=sid,
            packet_text=text,
            question_ids_json=encode([q["id"] for q in qs]),
            prompt_version=VERSION,
        )
        return db.get("bridge_packets", pid)

    return mutate("bridge_packet", sid, data, apply)


def get_packet(pid):
    with transaction() as db:
        p = found(db.get("bridge_packets", pid))
        visible(db, "study_sessions", p["session_id"], True)
        return p


def source_fields(b):
    url = b.get("url")
    if url:
        try:
            u = TypeAdapter(AnyHttpUrl).validate_python(url)
        except ValueError:
            valid(False)
        valid(not u.username and not u.password and clean(url) == url)
    text = b.get("excerpt")
    valid(
        (url or text)
        and (not text or isinstance(text, str))
        and isinstance(b.get("title") or url, str)
    )
    return dict(
        title=b.get("title") or url,
        url=url,
        excerpt=text,
        provenance="user_excerpt" if text else "link_only",
        content_hash=hashlib.sha256(text.encode()).hexdigest() if text else None,
    )


def source(db, b, origin="user"):
    id = db.put("sources", id=uid("src"), origin=origin, **source_fields(b))
    if b.get("concept_id"):
        visible(db, "concepts", b["concept_id"])
        db.put("concept_sources", concept_id=b["concept_id"], source_id=id)
    if b.get("session_id"):
        visible(db, "study_sessions", b["session_id"], True)
        db.put("session_sources", session_id=b["session_id"], source_id=id)
    return db.get("sources", id)


def new_source(b):
    with transaction(True) as db:
        return source(db, b)


def extract(db, kind, payload, pid):
    out: dict = dict(messages=[], attempts=[], warnings=[], summary="")
    if kind == "link":
        out["source"] = source_fields(dict(url=payload.strip()))
        return out
    if kind != "bridge_result" or not payload.strip().startswith(("{", "[", "```")):
        out["messages"] = [dict(role="unknown", text=payload)]
        return out
    from backend.app.services.calls import decode

    env = decode(payload)
    if (
        not isinstance(env, dict)
        or env.get("schema_version") != 1
        or not pid
        or env.get("bridge_id") != pid
    ):
        raise ValueError
    keys = json.loads(db.get("bridge_packets", pid)["question_ids_json"])
    for name in ("messages", "attempts", "evaluations"):
        if not isinstance(env.get(name, []), list):
            raise ValueError
    for m in env.get("messages", []):
        if (
            isinstance(m, dict)
            and m.get("role") in ("user", "assistant")
            and isinstance(m.get("text"), str)
            and 0 < len(m["text"]) <= 20000
        ):
            out["messages"].append(dict(role=m["role"], text=m["text"]))
        else:
            out["warnings"].append("역할 또는 본문이 잘못된 메시지 제외")
    if not out["messages"]:
        raise ValueError
    for a in env.get("attempts", []):
        if (
            not isinstance(a, dict)
            or a.get("question_id") not in keys
            or not isinstance(a.get("answer"), str)
            or not a["answer"].strip()
        ):
            out["warnings"].append("문제 ID 또는 답변 오류로 제외")
            continue
        idx = next(
            (
                i
                for i, m in enumerate(out["messages"])
                if m["role"] == "user" and a["answer"] in m["text"]
            ),
            None,
        )
        if idx is None:
            out["warnings"].append("학습자 원문에 없는 답변 제외")
            continue
        out["attempts"].append(
            dict(
                question_id=a["question_id"],
                answer_text=a["answer"],
                message_index=idx,
                assistance="unknown",
                reported=a.get("help_before_answer", "unknown"),
            )
        )
    for e in env.get("evaluations", []):
        try:
            if not isinstance(e, dict):
                raise ValueError
            matches = [
                a for a in out["attempts"] if a["question_id"] == e.get("question_id")
            ]
            if len(matches) != 1 or "evaluation" in matches[0]:
                raise ValueError
            a = matches[0]
            data = assessment.inputs(db, a)
            candidate = parse(
                {
                    "schema_version": 1,
                    **{k: v for k, v in e.items() if k != "question_id"},
                }
            )
            validate(
                candidate,
                a["answer_text"],
                {o["id"]: o["required"] for o in data["objectives"]},
                set(data["known"]),
            )
            a["evaluation"] = candidate.model_dump()
        except ValueError, TypeError:
            out["warnings"].append("평가 후보의 목표·인용·문제 연결 오류로 제외")
    for k in ("summary", "omissions"):
        if isinstance(env.get(k), str):
            out[k] = env[k]
    return out


def show(row):
    return dict(**row, preview=json.loads(row["parsed_json"] or "{}"))


def preview(b):
    kind = b.get("kind")
    raw = b.get("payload")
    valid(
        kind in ("bridge_result", "chat_text", "note", "link")
        and isinstance(raw, str)
        and raw.strip()
        and len(raw.encode()) <= 1000000
    )
    pid = b.get("bridge_packet_id")
    with transaction(True) as db:
        error = None
        parsed = None
        if kind == "bridge_result" and not pid:
            from backend.app.services.calls import decode

            try:
                pid = decode(raw).get("bridge_id")
            except ValueError, AttributeError:
                pass
        if pid and (not isinstance(pid, str) or not db.get("bridge_packets", pid)):
            error = "패킷을 찾지 못했습니다."
            pid = None
        try:
            if not error:
                parsed = extract(db, kind, raw, pid)
        except ValueError, TypeError, KeyError, RecursionError, Problem:
            error = "JSON 형식과 패킷 ID를 확인하세요."
        id = db.put(
            "intake_items",
            id=uid("ink"),
            kind=kind,
            status="draft",
            raw_payload=raw,
            payload_hash=digest(raw),
            bridge_packet_id=pid,
            parsed_json=encode(parsed) if parsed else None,
            error=error,
        )
        return show(db.get("intake_items", id))


def items(cursor, limit):
    with transaction() as db:
        return page(
            [
                show(r)
                for r in db.rows(
                    "select * from intake_items where status!='discarded' order by created_at desc"
                )
            ],
            cursor,
            limit,
        )


def discard(id):
    with transaction(True) as db:
        require(found(db.get("intake_items", id))["status"] == "draft")
        db.update("intake_items", id, status="discarded")
        return {"id": id}


def commit(id, b):
    def apply(db, data):
        item = found(db.get("intake_items", id))
        require(item["status"] != "discarded" and not item["error"])
        pid = item["bridge_packet_id"]
        old = db.one(
            "select * from intake_items where status='committed' and payload_hash=? and bridge_packet_id is ?",
            item["payload_hash"],
            pid,
        )
        if old:
            if id != old["id"]:
                db.update("intake_items", id, status="discarded")
            return json.loads(old["parsed_json"])["result"]
        out = show(item)["preview"]
        sid = (
            db.get("bridge_packets", pid)["session_id"]
            if pid
            else data.get("session_id")
        )
        cid = data.get("concept_id")
        result = {}
        s = visible(db, "study_sessions", sid, True) if sid else None
        if s and s["status"] != "completed":
            sessions.editable(db, sid, data, ("paused", "active"))
        elif s or out["messages"]:
            s = sessions.create(
                db,
                dict(
                    mode="free",
                    concept_id=s["primary_concept_id"] if s else cid,
                    parent_session_id=sid,
                ),
            )
            sid = s["id"]
        if cid and sid:
            visible(db, "concepts", cid)
            db.put(
                "session_concepts",
                conflict="ignore",
                concept_id=cid,
                session_id=sid,
                link_source="import",
            )
        if item["kind"] == "link":
            result["source_id"] = source(
                db, dict(**out["source"], concept_id=cid, session_id=sid), "intake"
            )["id"]
        roles = data.get("roles", {})
        help = data.get("assistance", {})
        valid(isinstance(roles, dict) and isinstance(help, dict))
        for i, m in enumerate(out["messages"]):
            role = roles.get(str(i), m["role"])
            valid(
                role in ("user", "assistant", "unknown")
                and (role == m["role"] or m["role"] == "unknown" and not pid)
            )
            attempts = [
                (j, a) for j, a in enumerate(out["attempts"]) if a["message_index"] == i
            ]
            qid = attempts[0][1]["question_id"] if attempts else None
            mid = sessions.add(
                db,
                sid,
                "answer" if attempts else "chat",
                m["text"],
                role,
                qid,
                "bridge_import" if pid else "intake_import",
                intake_item_id=id,
            )
            for j, a in attempts:
                assert s is not None
                level = help.get(str(j), "unknown")
                valid(level in ("unknown", "none", "answer_seen", "hint"))
                q = db.get("questions", a["question_id"])
                if not q["first_presented_at"]:
                    db.update("questions", q["id"], first_presented_at=now())
                aid = db.put(
                    "attempts",
                    id=uid("att"),
                    message_id=mid,
                    session_id=sid,
                    question_id=q["id"],
                    answer_text=a["answer_text"],
                    assistance=level,
                    timing="unspecified",
                    evaluation_state="pending",
                    is_mock=s["is_mock"],
                    origin="bridge_import",
                )
                if not s["is_mock"]:
                    create_card(db, q)
                if "evaluation" in a:
                    assessment.record(
                        db, db.get("attempts", aid), a["evaluation"], "bridge_model"
                    )
        if sid and out.get("summary"):
            sessions.add(
                db,
                sid,
                "notice",
                "Bridge 요약 (가져옴)\n" + out["summary"],
                "assistant",
                origin="bridge_import",
                intake_item_id=id,
            )
        result.update(id=id, session_id=sid)
        if sid and data.get("finish_session"):
            result.update(
                notes.finish_tx(
                    db,
                    sid,
                    {
                        "expected_row_version": db.get("study_sessions", sid)[
                            "row_version"
                        ]
                    },
                )
            )
        out["result"] = result
        db.update(
            "intake_items",
            id,
            status="committed",
            session_id=sid,
            parsed_json=encode(out),
            committed_at=now(),
        )
        return result

    return mutate("intake_commit", id, b, apply)
