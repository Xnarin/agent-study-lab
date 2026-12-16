import os

from backend.app.db.store import now, transaction
from backend.app.services import assessment
from backend.app.services.base import day, dev, prepared, require, valid


def simulated():
    return dev() and os.getenv("ASL_MOCK_VERIFIED") == "1"


def paused(db):
    if not simulated():
        return False
    tz = db.settings()["timezone"]
    today = day(now(), tz)
    calls = db.rows(
        "select started_at from ai_calls where provider_kind='mock' and started_at>=datetime('now','-2 day')"
    )
    return sum(day(c["started_at"], tz) == today for c in calls) >= int(
        os.getenv("ASL_MOCK_BUDGET", "200")
    )


def status():
    with transaction() as db:
        return dict(
            verified=False,
            connected=False,
            scopes=[],
            reason="실제 계정 검증 전입니다.",
            mock_verified=simulated(),
            automatic_paused=paused(db),
            budget=int(os.getenv("ASL_MOCK_BUDGET", "200")) if simulated() else 200,
        )


def unavailable():
    require(False, "not_connected", 503)


def models():
    with transaction() as db:
        return {
            "items": [
                r["model"]
                for r in db.rows(
                    "select distinct model from ai_calls where provider_kind='native' and model is not null"
                )
            ],
            "cursor": None,
        }


def evaluate(data, aid=None):
    ids = [aid] if aid else data.get("attempt_ids")
    valid(
        isinstance(ids, list)
        and 0 < len(ids) <= 100
        and all(isinstance(v, str) for v in ids)
        and len(set(ids)) == len(ids)
    )

    def prepare():
        require(simulated(), "not_connected", 503)
        result = []
        for id in ids:
            with transaction() as db:
                a = db.get("attempts", id)
            if (
                not a
                or not a["is_mock"]
                or a["evaluation_state"] not in ("pending", "failed")
            ):
                result.append(
                    dict(id=id, error="not_found" if not a else "invalid_transition")
                )
                continue
            with transaction(True) as db:
                db.update("attempts", id, evaluation_state="pending")
            assessment.evaluate(id, data.get("fixture"))
            with transaction() as db:
                result.append(
                    dict(
                        id=id,
                        evaluation_state=db.get("attempts", id)["evaluation_state"],
                    )
                )
        return {"items": result, "mock": True}

    return prepared(
        "evaluation_run", aid or ids, data, prepare, lambda db, value: value
    )
