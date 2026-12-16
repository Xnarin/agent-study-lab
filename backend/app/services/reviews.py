import json
from datetime import UTC, datetime

from fsrs import Card, Rating, Scheduler

from backend.app.db.cards import VERSION
from backend.app.db.store import encode, now, transaction, uid
from backend.app.services.assessment import detail
from backend.app.services.base import (
    Problem,
    mutate,
    page,
    require,
    valid,
    version,
    visible,
)


def due_rows(db):
    return db.rows(
        """select c.id,c.question_id,c.due_at,c.row_version,q.prompt_ko,q.concept_id,q.task_type from review_cards c join questions q on c.question_id=q.id where c.status='active' and not c.is_mock and not q.is_mock and c.due_at<=? order by c.due_at,c.id""",
        now(),
    )


def due(cursor, limit):
    with transaction() as db:
        return page(due_rows(db), cursor, limit)


def current(db, cid, data):
    card = visible(db, "review_cards", cid)
    version(card, data)
    require(card["status"] == "active" and card["due_at"] <= now())
    return card


def answer(cid, data):
    def apply(db, b):
        c = current(db, cid, b)
        skip = b.get("skip", False)
        body = b.get("answer_text", "")
        valid(
            isinstance(skip, bool)
            and isinstance(body, str)
            and len(body) <= 20000
            and (not body if skip else body.strip())
        )
        q = db.get("questions", c["question_id"])
        if not q["first_presented_at"]:
            db.update("questions", q["id"], first_presented_at=now())
        aid = db.put(
            "attempts",
            id=uid("att"),
            review_card_id=cid,
            question_id=q["id"],
            answer_text=body,
            assistance="answer_seen" if skip else "none",
            assistance_reason="skip" if skip else None,
            origin="app",
            timing="delayed",
            evaluation_state="pending",
            is_mock=False,
        )
        return detail(db, aid)

    return mutate("review_answer", cid, data, apply)


def schedule(state, rating, instant):
    card, _ = Scheduler().review_card(
        Card.from_dict(json.loads(state)),
        Rating[rating.capitalize()],
        review_datetime=instant,
    )
    return card


def rate(cid, data):
    def apply(db, b):
        c = current(db, cid, b)
        aid = b.get("attempt_id")
        a = visible(db, "attempts", aid)
        require(
            a["review_card_id"] == cid
            and (not c["last_reviewed_at"] or a["created_at"] > c["last_reviewed_at"])
        )
        rating = b.get("rating")
        valid(rating in ("again", "hard", "good", "easy"))
        instant = datetime.now(UTC)
        try:
            card = schedule(c["fsrs_state_json"], rating, instant)
            after = encode(card.to_dict())
        except Exception as exc:
            raise Problem("scheduling_failed", 503) from exc
        eid = db.put(
            "review_events",
            id=uid("rve"),
            attempt_id=aid,
            card_id=cid,
            rating=rating,
            reviewed_at=instant.isoformat(),
            prior_state_json=c["fsrs_state_json"],
            next_state_json=after,
            fsrs_lib_version=VERSION,
        )
        db.update(
            "review_cards",
            cid,
            row_version=c["row_version"] + 1,
            fsrs_state_json=after,
            fsrs_lib_version=VERSION,
            due_at=card.due.isoformat(),
            last_reviewed_at=instant.isoformat(),
        )
        return dict(
            event=db.get("review_events", eid), card=db.get("review_cards", cid)
        )

    return mutate("review_rate", cid, data, apply)
