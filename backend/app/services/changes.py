import difflib
import json

from backend.app.db.store import digest, now, transaction, uid
from backend.app.services import assessment, intake, notes
from backend.app.services.base import found, mutate, require, valid, version, visible


def invalidate(db, kind, id):
    db.execute(
        "update derived_evidence set invalidated_at=?,updated_at=? where ref_type=? and ref_id=? and invalidated_at is null",
        now(),
        now(),
        kind,
        id,
    )


def correct(aid, b):
    def apply(db, data):
        a = visible(db, "attempts", aid, True)
        prev = found(
            db.one(
                "select * from evaluations where attempt_id=? order by created_at desc",
                aid,
            )
        )
        valid(isinstance(data.get("reason"), str) and data["reason"].strip())
        try:
            assessment.record(
                db,
                a,
                dict(
                    schema_version=1,
                    objectives=data.get("objectives"),
                    misconception_ids=data.get("misconception_ids", []),
                ),
                "correction",
                reason=data["reason"],
                supersedes=prev["id"],
            )
        except ValueError:
            valid(False)
        invalidate(db, "evaluation", prev["id"])
        invalidate(db, "attempt", aid)
        return assessment.detail(db, aid, True)

    return mutate("correction", aid, b, apply)


def delete_attempt(db, aid):
    visible(db, "attempts", aid, True)
    invalidate(db, "attempt", aid)
    for r in db.rows("select id from evaluations where attempt_id=?", aid):
        invalidate(db, "evaluation", r["id"])
        db.execute("delete from evaluation_objectives where evaluation_id=?", r["id"])
    db.execute("delete from evaluations where attempt_id=?", aid)
    db.execute("update review_events set attempt_id=null where attempt_id=?", aid)
    db.execute("delete from attempts where id=?", aid)


def remove(kind, id, confirm, row_version=None):
    valid(confirm is True)
    with transaction(True) as db:
        if kind == "attempt":
            delete_attempt(db, id)
        elif kind == "session":
            s = visible(db, "study_sessions", id, True)
            version(s, {"expected_row_version": row_version})
            require(
                not db.one(
                    "select id from turn_requests where session_id=? and status in ('pending','streaming')",
                    id,
                ),
                "in_progress",
            )
            invalidate(db, "session", id)
            for r in db.rows("select id from attempts where session_id=?", id):
                delete_attempt(db, r["id"])
            for r in db.rows("select id from session_messages where session_id=?", id):
                invalidate(db, "message", r["id"])
            db.execute(
                "update study_sessions set parent_session_id=null,row_version=row_version+1,updated_at=? where parent_session_id=?",
                now(),
                id,
            )
            db.execute(
                "update session_messages set turn_request_id=null where session_id=?",
                id,
            )
            db.execute(
                "update intake_items set bridge_packet_id=null where bridge_packet_id in (select id from bridge_packets where session_id=?) and session_id is not ?",
                id,
                id,
            )
            db.execute(
                "delete from derived_evidence where doc_id in (select id from session_summaries where session_id=?)",
                id,
            )
            for table in (
                "turn_requests",
                "session_messages",
                "session_summaries",
                "session_concepts",
                "session_sources",
                "intake_items",
                "bridge_packets",
            ):
                db.execute(f"delete from {table} where session_id=?", id)
            db.execute("delete from study_sessions where id=?", id)
        elif kind == "source":
            visible(db, "sources", id)
            invalidate(db, kind, id)
            for table in ("session_sources", "concept_sources"):
                db.execute(f"delete from {table} where source_id=?", id)
            db.execute("delete from sources where id=?", id)
        return {"id": id, "deleted": True}


def change_source(id, b):
    with transaction(True) as db:
        old = visible(db, "sources", id)
        valid(b and set(b) <= {"title", "excerpt", "url"})
        fields = intake.source_fields({**old, **b})
        db.update(
            "sources",
            id,
            **fields,
            origin="user",
            link_checked_at=None,
            retrieved_at=None,
        )
        invalidate(db, "source", id)
        return db.get("sources", id)


def edit(cid, b):
    def apply(db, data):
        visible(db, "concepts", cid)
        rows = notes.revisions(db, cid)
        current = next((r for r in rows if r["status"] == "accepted"), None)
        base = current["revision"] if current else 0
        require(data.get("base_revision") == base, "stale_version", 409, current)
        body = data.get("markdown")
        valid(isinstance(body, str) and body.strip())
        n = db.one(
            "select coalesce(max(revision),0)+1 n from concept_note_revisions where concept_id=?",
            cid,
        )["n"]
        id = db.put(
            "concept_note_revisions",
            id=uid("cnr"),
            concept_id=cid,
            revision=n,
            base_revision=base or None,
            status="accepted",
            generator="user",
            markdown=body,
            input_hash=digest([base, body]),
            decided_at=now(),
        )
        if current:
            for r in notes.refs(db, current["id"]):
                if not r["invalidated_at"]:
                    notes.link(db, "concept_note", id, [(r["ref_type"], r["ref_id"])])
        return db.get("concept_note_revisions", id)

    return mutate("note_edit", cid, b, apply)


def decide(cid, n, accept):
    with transaction(True) as db:
        r = found(
            db.one(
                "select * from concept_note_revisions where concept_id=? and revision=? and generator!='mock'",
                cid,
                n,
            )
        )
        require(r["status"] == "proposed")
        if accept:
            latest = next(
                x for x in notes.revisions(db, cid) if x["status"] == "accepted"
            )
            require(r["base_revision"] == latest["revision"], "stale_version")
        db.update(
            "concept_note_revisions",
            r["id"],
            status="accepted" if accept else "rejected",
            decided_at=now(),
        )
        return db.get("concept_note_revisions", r["id"])


def enrich(db, rows):
    versions = {r["revision"]: r["markdown"] for r in rows}
    for r in rows:
        r["evidence"] = notes.refs(db, r["id"])
        r["stale"] = any(e["invalidated_at"] for e in r["evidence"])
        if r["status"] == "proposed":
            r["diff"] = "\n".join(
                difflib.unified_diff(
                    versions.get(r["base_revision"], "").splitlines(),
                    r["markdown"].splitlines(),
                    lineterm="",
                )
            )
    return rows


def cards(db, cid):
    rows = db.rows(
        "select c.*,q.prompt_ko,q.source_ids_json,q.content_version from review_cards c join questions q on c.question_id=q.id where concept_id=? and not c.is_mock",
        cid,
    )
    for r in rows:
        ids = json.loads(r.pop("source_ids_json"))
        sources = [db.get("sources", i) for i in ids]
        r["needs_review"] = bool(
            any(not s or s["updated_at"] > r["created_at"] for s in sources)
            or db.one(
                "select id from questions where question_key=? and content_version>?",
                r["question_key"],
                r["content_version"],
            )
            or db.one(
                "select id from concept_note_revisions where concept_id=? and generator='user' and created_at>?",
                cid,
                r["created_at"],
            )
        )
    return rows
