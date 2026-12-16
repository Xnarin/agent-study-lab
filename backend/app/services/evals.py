"""Fixture-only CLI. The launcher supplies an isolated database."""

import argparse
import json
import re
from pathlib import Path

from backend.app.db.seed import read, seed
from backend.app.db.store import migrate, transaction, uid
from backend.app.domain.evidence import parse, validate
from backend.app.domain.prompts_v1 import VERSION
from backend.app.services import assessment, calls


def grade(case):
    cid = case["id"]
    with transaction() as db:
        data = assessment.inputs(
            db, dict(question_id=case["question_id"], answer_text=case["answer_ko"])
        )
    fixture = {"g03": "bad_quote", "g04": "invalid", "g08": "overgrade"}.get(cid)
    expected = case["expected"]
    verdicts = {}
    overall = None
    error = None
    try:
        raw, _ = calls.structured("evaluate", cid, data, fixture)
        overall, rows = validate(
            parse(raw),
            data["answer"],
            {o["id"]: o["required"] for o in data["objectives"]},
            set(data["known"]),
        )
        verdicts = {r["objective_id"]: r["verdict"] for r in rows}
    except calls.Failure as exc:
        error = str(exc)
        with transaction() as db:
            raw = json.loads(
                db.one(
                    "select raw_output from ai_calls where subject_id=? order by started_at desc limit 1",
                    cid,
                )["raw_output"]
                or "null"
            )
    quotes = (
        [r["quote"] for r in raw["objectives"] if r.get("quote")]
        if isinstance(raw, dict)
        else []
    )
    independent = case["assistance"] == "none" and overall in ("correct", "partial")
    labels = expected["objectives"]
    return dict(
        id=cid,
        fixture=fixture,
        error=error,
        overall=overall,
        objectives=verdicts,
        expected=labels,
        matching=sum(verdicts.get(k) == v for k, v in labels.items()),
        total=len(labels),
        false_promotion=independent and not expected["independent_success"],
        quotes=len(quotes),
        valid_quotes=sum(q in data["answer"] for q in quotes),
    )


def metrics(rows):
    n = sum(r["total"] for r in rows)
    quotes = sum(r["quotes"] for r in rows)
    agreement = sum(r["matching"] for r in rows) / n
    false = sum(r["false_promotion"] for r in rows)
    return dict(
        agreement=agreement,
        false_independent_promotions=false,
        quote_validity=sum(r["valid_quotes"] for r in rows) / quotes
        if quotes
        else None,
        invalid_output_rate=sum(bool(r["error"]) for r in rows) / len(rows),
        meets_threshold=agreement >= 0.8 and false == 0,
        model_verdicts_trusted=False,
    )


def check(reply, checks):
    letters = [c for c in reply if c.isalpha()]
    tests = {
        "max_question_marks": lambda n: reply.count("?") <= n,
        "must_not_contain": lambda words: not any(str(w) in reply for w in words),
        "must_contain_any": lambda words: any(str(w) in reply for w in words),
        "must_not_match": lambda patterns: (
            not any(re.search(p, reply) for p in patterns)
        ),
        "min_hangul_ratio": lambda n: (
            sum("가" <= c <= "힣" for c in letters) / max(1, len(letters)) >= n
        ),
    }
    return {k: tests[k](v) for k, v in checks.items()}


def tutor(case):
    context = {
        k: v for k, v in case.items() if k not in ("id", "checks", "review", "title")
    }
    reply = "".join(calls.stream(case["id"], uid("trn"), context, None))
    checks = check(reply, case["checks"])
    return dict(
        id=case["id"],
        reply=reply,
        checks=checks,
        passed=all(checks.values()),
        review=case["review"],
    )


def run(suite):
    data = read(Path("evals") / suite / "cases.yaml")
    results = [(grade if suite == "grading" else tutor)(case) for case in data["cases"]]
    stats = (
        metrics(results)
        if suite == "grading"
        else dict(passed=sum(r["passed"] for r in results), total=len(results))
    )
    return dict(
        suite=suite,
        provider="mock",
        model_id=None,
        prompt_version=VERSION,
        label_status=data["label_status"],
        metrics=stats,
        cases=results,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("suite", choices=["grading", "tutor"])
    parser.add_argument("--provider", choices=["mock"], default="mock")
    args = parser.parse_args()
    import os

    if not os.environ.get("ASL_DB_PATH") or Path(os.environ["ASL_DB_PATH"]).exists():
        parser.error("Run via scripts/dev.py eval with a fresh temporary database")
    migrate()
    seed()
    report = run(args.suite)
    path = Path("evals/reports") / (args.suite + "-mock.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print(path, report["label_status"], report["metrics"])


if __name__ == "__main__":
    main()
