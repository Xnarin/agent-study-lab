from importlib.metadata import version

from fsrs import Card

from backend.app.db.store import encode, uid

VERSION = version("fsrs")


def create_card(db, q, replace=False):
    if not q["card_eligible"] or q["transfer"] or q["task_type"] == "application":
        return None
    old = db.one(
        "select * from review_cards where question_key=? order by created_at desc",
        q["question_key"],
    )
    if old:
        if not replace or old["question_id"] == q["id"] or old["status"] != "active":
            return None
        db.update(
            "review_cards",
            old["id"],
            status="suspended",
            suspend_reason="content_version",
            row_version=old["row_version"] + 1,
        )
    card = Card()
    return db.put(
        "review_cards",
        id=uid("crd"),
        question_id=q["id"],
        question_key=q["question_key"],
        status="active",
        row_version=1,
        due_at=card.due.isoformat(),
        fsrs_lib_version=VERSION,
        fsrs_state_json=encode(card.to_dict()),
        is_mock=False,
    )
