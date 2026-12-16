import json
import re

from backend.app.db.store import encode, now, transaction, uid
from backend.app.domain.evidence import parse, validate
from backend.app.domain.prompts_v1 import PROMPTS, VERSION, clean
from backend.app.providers.mock import Failure, Mock


def log(kind, subject, start, error=None, raw=None):
    with transaction(True) as db:
        return db.put(
            "ai_calls",
            id=uid("aic"),
            kind=kind,
            provider_kind="mock",
            status="failed" if error else "succeeded",
            error_code=error,
            raw_output=encode(clean(raw)) if error and raw is not None else None,
            prompt_version=VERSION,
            subject_id=subject,
            started_at=start,
            finished_at=now(),
        )


def stream(tid, rid, context, fixture):
    start = now()
    body = ""
    try:
        for chunk in Mock().run_turn(
            dict(
                prompt_version=VERSION,
                instructions=PROMPTS["turn"],
                messages=clean(context),
                fixture=fixture,
            ),
            rid,
        ):
            body += chunk
            yield chunk
        if not body.strip():
            raise Failure("invalid_output")
    except Failure as exc:
        log("turn", tid, start, str(exc), body)
        raise
    log("turn", tid, start)


def decode(raw):
    if not isinstance(raw, str):
        return raw
    block = re.search(r"```json\s*(.*?)```", raw, re.S)
    return json.loads(block[1] if block else raw)


def structured(kind, subject, data, fixture=None):
    start = now()
    raw = None
    try:
        raw = Mock().run_structured(
            kind,
            dict(
                **clean(data),
                prompt_version=VERSION,
                instructions=PROMPTS[kind] + " JSON 한 블록으로 반환하세요.",
                fixture=fixture,
            ),
        )
        result = decode(raw)
        if not isinstance(result, dict):
            raise ValueError
        if kind == "evaluate":
            validate(
                parse(result),
                data["answer"],
                {o["id"]: o["required"] for o in data["objectives"]},
                set(data["known"]),
            )
        elif kind == "generate_question":
            if (
                not result["prompt_ko"]
                or not result["rubric"]
                or not result["expected_answer_ko"]
                or not result["objective_ids"]
                or not set(result["objective_ids"]) <= set(data["objective_ids"])
            ):
                raise ValueError
        else:
            if not result["markdown"].strip():
                raise ValueError
            if kind == "summarize_session" and not set(result["concept_ids"]) <= set(
                data["concept_ids"]
            ):
                raise ValueError
    except (ValueError, KeyError, AttributeError, TypeError, Failure) as exc:
        code = str(exc) if isinstance(exc, Failure) else "invalid_output"
        log(kind, subject, start, code, raw)
        raise Failure(code) from exc
    return result, log(kind, subject, start)
