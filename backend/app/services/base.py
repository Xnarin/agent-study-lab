import json
import os
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

from backend.app.db.store import digest, encode, now, transaction


class Problem(Exception):
    def __init__(self, code="invalid_transition", status=409, current=None):
        self.code, self.status, self.current = code, status, current


def require(ok, code="invalid_transition", status=409, current=None):
    if not ok:
        raise Problem(code, status, current)


def valid(ok):
    require(ok, "invalid_input", 422)


def found(row):
    require(row, "not_found", 404)
    return row


def dev():
    return os.getenv("ASL_DEV") == "1"


def provider(db):
    return (
        os.getenv("ASL_PROVIDER", db.settings()["provider"])
        if dev()
        else ("bridge" if db.settings()["provider"] == "bridge" else "offline")
    )


def visible(db, table, id, mock=False):
    row = found(db.get(table, id))
    return found(row if not row.get("is_mock") or dev() and mock else None)


def version(row, data):
    valid(type(data.get("expected_row_version")) is int)
    require(
        row["row_version"] == data["expected_row_version"], "stale_version", 409, row
    )


def day(iso, tz):
    return datetime.fromisoformat(iso).astimezone(ZoneInfo(tz)).date().isoformat()


def page(items, cursor=0, limit=50):
    valid(cursor >= 0 and 1 <= limit <= 100)
    end = cursor + limit
    return {"items": items[cursor:end], "cursor": end if end < len(items) else None}


def mutate(scope, target, data, fn):
    valid(
        all(
            data.get(k) is None or isinstance(data[k], str)
            for k in (
                "concept_id",
                "question_id",
                "answer_to_question_id",
                "parent_session_id",
                "attempt_id",
                "fixture",
                "evaluation_fixture",
            )
        )
    )
    rid = data.get("request_id")
    try:
        valid(str(uuid.UUID(str(rid), version=4)) == rid)
    except ValueError:
        valid(False)
    signature = digest([scope, target, data])
    error = None
    with transaction(True) as db:
        old = db.one("select * from request_log where request_id=?", rid)
        if old:
            require(old["payload_hash"] == signature, "idempotency_mismatch")
            require(old["status"] != "in_progress", "in_progress")
            response = json.loads(old["response_json"])
            if old["status"] == "failed":
                raise Problem(**response)
            return response
        db.put(
            "request_log",
            request_id=rid,
            scope=scope,
            payload_hash=signature,
            status="in_progress",
        )
        try:
            with db.conn.begin_nested():
                response = fn(db, data)
        except Problem as exc:
            error = exc
            response = vars(exc)
        db.execute(
            "update request_log set status=?,response_json=?,updated_at=? where request_id=?",
            "failed" if error else "completed",
            encode(response),
            now(),
            rid,
        )
    if error:
        raise error
    return response


def prepared(scope, target, data, prepare, apply):
    """Commit request identity before provider work and replay only its final result."""
    rid = data.get("request_id")
    try:
        valid(str(uuid.UUID(str(rid), version=4)) == rid)
    except ValueError:
        valid(False)
    sig = digest([scope, target, data])
    with transaction(True) as db:
        old = db.one("select * from request_log where request_id=?", rid)
        if old:
            require(old["payload_hash"] == sig, "idempotency_mismatch")
            require(old["status"] != "in_progress", "in_progress")
            saved = json.loads(old["response_json"])
            if old["status"] == "failed":
                raise Problem(**saved)
            return saved
        db.put(
            "request_log",
            request_id=rid,
            payload_hash=sig,
            scope=scope,
            status="in_progress",
        )
    try:
        value = prepare()
        with transaction(True) as db:
            result = apply(db, value)
            db.execute(
                "update request_log set status='completed',response_json=?,updated_at=? where request_id=?",
                encode(result),
                now(),
                rid,
            )
            return result
    except Exception as exc:
        error = exc if isinstance(exc, Problem) else Problem("invalid_input", 422)
        with transaction(True) as db:
            db.execute(
                "update request_log set status='failed',response_json=?,updated_at=? where request_id=?",
                encode(vars(error)),
                now(),
                rid,
            )
        raise
