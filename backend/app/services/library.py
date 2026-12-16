import json
import re
import unicodedata
from datetime import UTC, datetime, timedelta

from backend.app.db.cards import create_card
from backend.app.db.seed import load_question, template
from backend.app.db.store import encode, transaction
from backend.app.services import views
from backend.app.services.base import page, require, valid, version, visible


def concept_update(cid, b):
    with transaction(True) as db:
        visible(db, "concepts", cid)
        valid(b and set(b) <= {"priority_override", "user_aliases", "archived"})
        valid(b.get("priority_override") in (None, "P0", "P1", "P2"))
        valid(isinstance(b.get("archived", False), bool))
        if "user_aliases" in b:
            values = b.pop("user_aliases")
            valid(
                isinstance(values, list)
                and all(isinstance(x, str) and x.strip() for x in values)
            )
            b["user_aliases_json"] = encode(values)
        db.update("concepts", cid, **b)
        return db.get("concepts", cid)


def create(b):
    with transaction(True) as db:
        track = b.get("track_id")
        cid = b.get("id")
        title = b.get("title_ko")
        valid(
            isinstance(track, str)
            and isinstance(cid, str)
            and re.fullmatch(re.escape(track) + r"\.[a-z0-9_]+", cid)
        )
        visible(db, "tracks", track)
        valid(
            isinstance(title, str)
            and title.strip()
            and b.get("priority") in ("P0", "P1", "P2")
            and type(b.get("estimated_minutes")) is int
            and b["estimated_minutes"] > 0
        )
        require(not db.get("concepts", cid))
        n = db.one(
            "select coalesce(max(ordinal),0)+1 n from concepts where track_id=?", track
        )["n"]
        db.put(
            "concepts",
            id=cid,
            title_ko=title,
            title_en=b.get("title_en") or title,
            priority=b["priority"],
            track_id=track,
            ordinal=n,
            estimated_minutes=b["estimated_minutes"],
            origin="user",
            aliases_json="[]",
            detail_level="outline",
            archived=False,
        )
        t = template(cid, title)
        db.put(
            "concept_objectives",
            concept_id=cid,
            origin="template",
            ordinal=0,
            archived=False,
            **t["objectives"][0],
        )
        load_question(db, cid, "template", t["questions"][0])
        return db.get("concepts", cid)


def objective(cid, b):
    with transaction(True) as db:
        visible(db, "concepts", cid)
        id = b.get("id")
        desc = b.get("description_ko")
        valid(
            isinstance(id, str)
            and re.fullmatch(re.escape(cid) + r"\.o\.[a-z0-9_]+", id)
            and not id.endswith(".core")
        )
        origin = b.get("origin", "user")
        valid(
            origin in ("model_proposed", "user")
            and isinstance(desc, str)
            and desc.strip()
            and type(b.get("required")) is bool
        )
        if origin == "model_proposed":
            valid(b.get("accepted") is True)
        require(not db.get("concept_objectives", id))
        db.put(
            "concept_objectives",
            id=id,
            concept_id=cid,
            description_ko=desc,
            required=b["required"],
            origin=origin,
            archived=False,
            ordinal=len(views.objectives(db, cid)),
        )
        return db.get("concept_objectives", id)


def link(sid, cid, expected, remove):
    with transaction(True) as db:
        s = visible(db, "study_sessions", sid, True)
        version(s, {"expected_row_version": expected})
        visible(db, "concepts", cid)
        if remove:
            db.execute(
                "delete from session_concepts where session_id=? and concept_id=?",
                sid,
                cid,
            )
        else:
            db.put(
                "session_concepts",
                conflict="ignore",
                session_id=sid,
                concept_id=cid,
                link_source="user",
            )
        db.update("study_sessions", sid, row_version=expected + 1)
        return db.get("study_sessions", sid)


def suspend(id, b, pause):
    with transaction(True) as db:
        c = visible(db, "review_cards", id)
        version(c, b)
        require(c["status"] == ("active" if pause else "suspended"))
        if pause:
            valid(isinstance(b.get("reason"), str) and b["reason"].strip())
        else:
            require(
                not db.one(
                    "select id from review_cards where question_key=? and status='active'",
                    c["question_key"],
                )
            )
        db.update(
            "review_cards",
            id,
            row_version=c["row_version"] + 1,
            status="suspended" if pause else "active",
            suspend_reason=b.get("reason") if pause else None,
        )
        return db.get("review_cards", id)


def add_card(qid):
    with transaction(True) as db:
        q = visible(db, "questions", qid)
        require(
            q["origin"] == "generated"
            and not q["transfer"]
            and q["task_type"] != "application"
        )
        require(
            not db.one(
                "select id from review_cards where question_key=? and status='active'",
                q["question_key"],
            )
        )
        db.update("questions", qid, card_eligible=True)
        create_card(db, db.get("questions", qid))
        return db.one(
            "select * from review_cards where question_key=? order by created_at desc",
            q["question_key"],
        )


def stats(areas, attempts, cutoff):
    assessed: set[str] = set()
    misconceptions: dict[str, set] = {}
    counts = dict(
        total=len(areas),
        answers=len(attempts),
        assisted=0,
        independent=0,
        success=0,
        delayed=0,
        delayed_correct=0,
        transfer=0,
        transfer_correct=0,
        incorrect=0,
        unassessed=0,
        pending=0,
    )
    for a in attempts:
        e = next(iter(a["evaluations"][-1:]), None)
        if not e or e["needs_confirmation"] or e["is_mock"]:
            counts["pending"] += 1
            continue
        assessed.update(
            o["objective_id"] for o in e["objectives"] if o["verdict"] != "unassessed"
        )
        if a["created_at"] >= cutoff and a["session_id"]:
            for id in json.loads(e["misconception_ids_json"]):
                misconceptions.setdefault(id, set()).add(a["session_id"])
        if e["verdict"] == "unassessed":
            counts["unassessed"] += 1
            continue
        counts["incorrect"] += int(e["verdict"] == "incorrect")
        if a["assistance"] != "none":
            counts["assisted"] += 1
            continue
        counts["independent"] += 1
        counts["success"] += int(e["verdict"] in ("correct", "partial"))
        category = (
            "transfer"
            if a["transfer"] or a["task_type"] == "application"
            else "delayed"
            if a["timing"] == "delayed"
            else ""
        )
        if category:
            counts[category] += 1
            counts[category + "_correct"] += int(e["verdict"] == "correct")
    return dict(
        **counts,
        assessed=len(areas & assessed),
        recurring=[k for k, v in misconceptions.items() if len(v) >= 2],
    )


def progress():
    with transaction() as db:
        cutoff = (datetime.now(UTC) - timedelta(days=30)).isoformat()
        items = []
        tracks: dict[str, dict] = {}
        for c in views.catalog(db):
            cid = c["id"]
            areas = {r["id"] for r in views.objectives(db, cid)}
            ev, attempts = views.evidence(db, cid)
            bucket = tracks.setdefault(
                c["track_id"], dict(title=c["track"], areas=set(), attempts=[])
            )
            bucket["areas"].update(areas)
            bucket["attempts"].extend(attempts)
            due = db.one(
                "select min(c.due_at) due from review_cards c join questions q on q.id=c.question_id where q.concept_id=? and not c.is_mock and c.status='active'",
                cid,
            )
            items.append(
                dict(
                    id=cid,
                    title=c["title_ko"],
                    track=c["track_id"],
                    evidence=ev,
                    next_due=due["due"],
                    **stats(areas, attempts, cutoff),
                )
            )
        return dict(
            items=items,
            tracks=[
                dict(id=k, title=v["title"], **stats(v["areas"], v["attempts"], cutoff))
                for k, v in tracks.items()
            ],
        )


SEARCH = {
    "practice": "select id,id target,created_at stamp,title||' '||coalesce(hypothesis_ko,'')||' '||coalesce(expected_ko,'')||' '||coalesce(actual_ko,'')||' '||coalesce(reflection_ko,'')||' '||coalesce(platform,'') body from practice_records where not is_mock",
    "artifact": "select id,id target,created_at stamp,title||' '||content_text body from artifacts",
    "til": "select id,local_date target,created_at stamp,markdown body from til_revisions t where generator!='mock' and status='accepted' and revision=(select max(revision) from til_revisions where local_date=t.local_date and status='accepted' and generator!='mock')",
    "concept": "select id,id target,updated_at stamp,title_ko||' '||coalesce(title_en,'')||' '||coalesce((select group_concat(value,' · ') from json_each(aliases_json)),'')||' '||coalesce((select group_concat(value,' · ') from json_each(user_aliases_json)),'') body from concepts where not archived",
    "message": "select m.id,m.session_id target,m.created_at stamp,m.body from session_messages m join study_sessions s on m.session_id=s.id where not s.is_mock",
    "summary": "select m.id,m.session_id target,m.created_at stamp,m.markdown body from session_summaries m join study_sessions s on m.session_id=s.id where not s.is_mock and m.status='accepted'",
    "note": "select n.id,n.concept_id target,n.created_at stamp,n.markdown body from concept_note_revisions n where generator!='mock' and status='accepted' and revision=(select max(revision) from concept_note_revisions where concept_id=n.concept_id and status='accepted' and generator!='mock')",
    "source": "select id,id target,updated_at stamp,title||' '||coalesce(url,'')||' '||coalesce(excerpt,'') body from sources",
}


def search(q, types, cursor, limit):
    keys = types.split(",") if types else list(SEARCH)
    valid(all(k in SEARCH for k in keys))
    query = unicodedata.normalize("NFC", q.strip())
    with transaction() as db:
        db.conn.connection.driver_connection.create_function(
            "nfc", 1, lambda s: unicodedata.normalize("NFC", s)
        )
        hits = []
        for k in keys:
            sql = (
                "select id,target,stamp,nfc(body) text,instr(lower(nfc(body)),lower(?)) pos from ("
                + SEARCH[k]
                + ") where instr(lower(nfc(body)),lower(?))>0"
            )
            for r in db.rows(sql, query, query):
                pos = r.pop("pos") - 1
                start = max(0, pos - 44)
                snippet = r.pop("text")[start : pos + len(query) + 68]
                hits.append(
                    dict(
                        **r,
                        type=k,
                        snippet=snippet,
                        offset=pos - start,
                        length=len(query),
                    )
                )
    result = page(sorted(hits, key=lambda x: x["stamp"], reverse=True), cursor, limit)
    return dict(
        **result,
        groups={k: [r for r in result["items"] if r["type"] == k] for k in keys},
    )
