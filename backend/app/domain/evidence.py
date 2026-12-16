import json
import re
import unicodedata
from typing import Literal

from pydantic import BaseModel

from .enums import VALUES


def timing(review, explained, earlier):
    if review:
        return "delayed"
    if explained:
        return "immediate"
    return "delayed" if earlier else "unspecified"


def assistance(events, skip=False, imported=False):
    if skip or any(e in events for e in ("reveal", "disclose_help", "solution")):
        return "answer_seen"
    if "hint" in events or "assistant" in events:
        return "hint"
    return "unknown" if imported else "none"


class Objective(BaseModel, extra="forbid"):
    objective_id: str
    verdict: str
    quote: str | None = None
    reason_ko: str | None = None


class Evaluation(BaseModel, extra="forbid"):
    schema_version: Literal[1]
    objectives: list[Objective]
    misconception_ids: list[str] = []
    new_misconception_ko: str | None = None
    feedback_ko: str | None = None


def parse(raw):
    if isinstance(raw, str):
        block = re.search(r"```json\s*(.*?)```", raw, re.S)
        raw = json.loads(block[1] if block else raw)
    return Evaluation.model_validate(raw)


def validate(result, answer, objectives, known):
    ids = [o.objective_id for o in result.objectives]
    if (
        len(ids) != len(objectives)
        or set(ids) != set(objectives)
        or not set(result.misconception_ids) <= known
    ):
        raise ValueError("objective/misconception")
    text = unicodedata.normalize("NFC", answer)
    unknown = text.strip() in ("", "모르겠다")
    if unknown:
        result.misconception_ids = []
        result.new_misconception_ko = None
    rows = []
    for o in result.objectives:
        if o.verdict not in VALUES["verdict"]:
            raise ValueError("verdict")
        quote = unicodedata.normalize("NFC", o.quote) if o.quote is not None else None
        start = text.index(quote) if quote is not None else None
        rows.append(
            dict(
                objective_id=o.objective_id,
                verdict="incorrect" if unknown else o.verdict,
                quote=quote,
                quote_start=start,
                quote_end=start + len(quote)
                if start is not None and quote is not None
                else None,
                reason_ko=o.reason_ko,
            )
        )
    required = [r for r in rows if objectives[r["objective_id"]]] or rows
    values = {r["verdict"] for r in rows}
    if all(r["verdict"] == "correct" for r in required):
        overall = "correct"
    elif values == {"unassessed"}:
        overall = "unassessed"
    elif not values & {"correct", "partial"}:
        overall = "incorrect"
    else:
        overall = "partial"
    return overall, rows


def derive(required, attempts, submitted=False):
    covered = set()
    latest = {}
    positive = engineering = False
    application = submitted
    failures = set()
    for a in attempts:
        if a["is_mock"] or not a["evaluations"]:
            continue
        e = a["evaluations"][-1]
        if e.get("needs_confirmation") or e.get("is_mock"):
            continue
        for r in e["objectives"]:
            oid, v = r["objective_id"], r["verdict"]
            if oid not in required or v == "unassessed":
                continue
            positive |= v in ("correct", "partial")
            if a["assistance"] != "none":
                continue
            latest[oid] = dict(verdict=v, evaluator=e["evaluator_kind"])
            if v == "correct" and a["task_type"] != "recall":
                covered.add(oid)
            if v != "correct" and a.get("session_id"):
                failures.add(a["session_id"])
        if a["assistance"] == "none" and e["verdict"] == "correct":
            application |= bool(a["transfer"]) or a["task_type"] == "application"
            engineering |= a["task_type"] == "engineering"
    level = 1 if positive else 0
    if required and covered == required:
        level = 2 + int(application) + int(application and engineering)
    return dict(
        level=f"L{level}",
        covered=sorted(covered),
        latest=latest,
        needs_review=any(latest[o]["verdict"] != "correct" for o in covered),
        failures=len(failures),
    )
