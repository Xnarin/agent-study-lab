import hashlib
import json
import re
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from backend.app.db.store import digest, encode, now, transaction, uid
from backend.app.domain.prompts_v1 import PATTERN, clean
from backend.app.services import changes, notes
from backend.app.services.base import day, found, mutate, page, require, valid

EVENTS = {
    "message": "select e.id,e.created_at,e.session_id,e.body content,e.role,e.origin from session_messages e join study_sessions s on s.id=e.session_id where not s.is_mock and e.status='complete'",
    "attempt": "select e.id,e.created_at,e.session_id,e.answer_text content,e.message_id,q.concept_id from attempts e join questions q on q.id=e.question_id where not e.is_mock",
    "evaluation": "select e.id,e.created_at,a.session_id,e.attempt_id,a.message_id,q.concept_id,e.evaluator_kind,e.verdict from evaluations e join attempts a on a.id=e.attempt_id join questions q on q.id=a.question_id where not e.is_mock and not a.is_mock",
    "practice": "select e.id,e.created_at,e.session_id,e.title content,e.verification,e.updated_at,e.actual_ko,e.reflection_ko,e.kind from practice_records e where not e.is_mock",
    "artifact": "select e.id,e.created_at,e.session_id,e.practice_id,e.content_text content,e.include_in_export from artifacts e where 1=1",
}
LABELS = dict(
    message="메시지",
    attempt="답변",
    evaluation="평가",
    practice="실습",
    artifact="산출물",
)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def check_date(value):
    try:
        valid(date.fromisoformat(value).isoformat() == value)
    except ValueError, TypeError:
        valid(False)
    return value


def events(db, d, tz):
    valid(date.min < date.fromisoformat(d) < date.max)
    start = datetime.combine(date.fromisoformat(d), time.min, tzinfo=ZoneInfo(tz))
    bounds = [(start + timedelta(days=i)).astimezone(UTC).isoformat() for i in (0, 1)]
    rows = []
    for k, sql in EVENTS.items():
        for r in db.rows(
            sql + " and e.created_at>=? and e.created_at<? order by e.created_at,e.id",
            *bounds,
        ):
            r["type"] = k
            rows.append(r)
    return rows


def excluded(r, ids):
    return any(
        r.get(k) in ids
        for k in ("id", "attempt_id", "message_id", "practice_id", "session_id")
    ) or not r.get("include_in_export", True)


def meaningful(rows):
    return any(
        r["type"] in ("practice", "attempt")
        or (r.get("role") == "user" and len(r["content"].strip()) >= 20)
        for r in rows
    )


def collect(db, rows, ids):
    used = [r for r in rows if not excluded(r, ids)]
    concepts = set()
    refs = {(r["type"], r["id"]) for r in used}
    for r in used:
        if r.get("concept_id"):
            concepts.add(r["concept_id"])
        if r.get("session_id"):
            concepts.update(
                x["concept_id"]
                for x in db.rows(
                    "select concept_id from session_concepts where session_id=?",
                    r["session_id"],
                )
            )
        if r["type"] == "practice":
            concepts.update(
                x["concept_id"]
                for x in db.rows(
                    "select concept_id from practice_concepts where practice_id=?",
                    r["id"],
                )
            )
    titles = []
    sources = {}
    for cid in sorted(concepts):
        titles.append(clean(db.get("concepts", cid)["title_ko"]))
        for s in db.rows(
            "select id,title,provenance from sources join concept_sources on source_id=id where concept_id=? order by id",
            cid,
        ):
            if s["id"] not in ids:
                refs.add(("source", s["id"]))
                sources[s["id"]] = s
    return used, titles, sources, refs


def template(d, used, titles, sources):
    topic = ", ".join(titles) or "자유 학습"
    title = f"{d} TIL | {topic}"
    review = any(
        r["type"] == "evaluation" and r["evaluator_kind"] == "correction" for r in used
    )
    labs = [
        "- "
        + clean(r["content"]).replace("\n", " ")
        + " ("
        + ("사용자 제출" if r["verification"] == "user_submitted" else "사용자 보고")
        + ")"
        for r in used
        if r["type"] == "practice"
    ]
    labels = dict(
        link_only="링크만",
        user_excerpt="발췌",
        verified_excerpt="확인",
        unverified_model="미확인",
    )
    lines = [
        "# " + title,
        "## 다룬 개념",
        topic,
        "## 헷갈렸던 부분과 교정",
        "정정한 답변을 다시 살펴보기" if review else "기록한 교정 없음",
    ]
    if labs:
        lines += ["## 직접 적용한 내용", "\n".join(labs)]
    lines += [
        "## 다음에 확인할 것",
        topic + "에 대해 내 말로 설명해 보기",
        "## 참고 자료",
        "\n".join(
            "- " + clean(s["title"]) + " (" + labels[s["provenance"]] + ")"
            for s in sources.values()
        )
        or "연결된 자료 없음",
    ]
    return "\n\n".join(lines)


def risks(markdown, rows, ids):
    reasons = set()
    if (
        "[가림]" in markdown
        or PATTERN.search(markdown)
        or re.search(
            r"-----BEGIN .*PRIVATE KEY|[\w.+-]+@[\w.-]+\.\w+|01[016789][- ]?\d{3,4}[- ]?\d{4}",
            markdown,
        )
    ):
        reasons.add("민감정보")
    if any(i in markdown for i in ids):
        reasons.add("제외된 기록")
    fragments = {markdown[i : i + 20] for i in range(len(markdown) - 19)}
    for r in rows:
        body = r.get("content", "").strip()
        if r.get("origin") == "app_template":
            body = "\n".join(
                line for line in body.splitlines() if not line.endswith(" (링크만)")
            )
        if excluded(r, ids):
            if r["id"] in markdown or (body and body in markdown):
                reasons.add("제외된 기록")
            continue
        if PATTERN.search(encode(r)):
            reasons.add("근거에 민감정보 포함")
        if (
            r["type"] in ("message", "attempt", "artifact")
            and len(body) >= 20
            and any(body[i : i + 20] in fragments for i in range(len(body) - 19))
        ):
            reasons.add("원문 인용")
    return sorted(reasons)


def revisions(db, d):
    return db.rows(
        "select * from til_revisions where local_date=? order by revision desc", d
    )


def current(versions):
    return next((v for v in versions if v["status"] == "accepted"), None)


def build(db, d, b, edit=False):
    check_date(d)
    versions = revisions(db, d)
    prev = current(versions)
    base = prev["revision"] if prev else 0
    if edit:
        require(prev and b.get("base_revision") == base, "stale_version", 409, prev)
    tz = db.settings()["timezone"]
    ids = b.get("exclusions", json.loads(prev["exclusions_json"]) if prev else [])
    valid(isinstance(ids, list) and all(isinstance(x, str) and x for x in ids))
    ids = sorted(set(ids))
    rows = events(db, d, tz)
    if "exclusions" in b:
        allowed = {r["id"] for r in rows}
        if prev:
            allowed.update(json.loads(prev["exclusions_json"]))
        valid(set(ids) <= allowed)
    used, titles, sources, refs = collect(db, rows, ids)
    if not meaningful(used):
        valid(not edit)
        return dict(result="no_content", revision=None)
    key = digest([tz, used, titles, sources, ids])
    if not edit:
        for v in versions:
            if (
                v["input_hash"] == key
                and (v == prev or v["base_revision"] == base)
                and not any(e["invalidated_at"] for e in notes.refs(db, v["id"]))
            ):
                return dict(result="til_prepared", revision=v, reused=True)
    body = template(d, used, titles, sources)
    if edit and "markdown" in b:
        body = b["markdown"]
        valid(isinstance(body, str) and body.strip() and len(body) <= 1000000)
        body = clean(body)
    status = (
        "proposed" if not edit and prev and prev["generator"] == "user" else "accepted"
    )
    number = versions[0]["revision"] + 1 if versions else 1
    id = db.put(
        "til_revisions",
        id=uid("til"),
        local_date=d,
        timezone=tz,
        revision=number,
        base_revision=base or None,
        status=status,
        generator="user" if edit else "template",
        title=body.splitlines()[0].lstrip("# "),
        tags_json=encode(titles),
        markdown=body,
        exclusions_json=encode(ids),
        input_hash=key,
        content_hash=sha(body),
        decided_at=now() if status == "accepted" else None,
    )
    notes.link(db, "til", id, refs)
    return dict(
        result="til_prepared", revision=db.get("til_revisions", id), reused=False
    )


def prepare(d, b, edit=False):
    return mutate(
        "til_edit" if edit else "til_prepare",
        d,
        b,
        lambda db, data: build(db, d, data, edit),
    )


def close(b, trigger="manual"):
    def apply(db, data):
        d = check_date(data.get("local_date", day(now(), db.settings()["timezone"])))
        result = build(db, d, {})
        db.put(
            "daily_closes",
            conflict="ignore",
            local_date=d,
            trigger=trigger,
            result=result["result"],
            closed_at=now(),
        )
        db.execute(
            "update daily_closes set result=?,updated_at=? where local_date=? and result<>?",
            result["result"],
            now(),
            d,
            result["result"],
        )
        return dict(**result, local_date=d)

    return mutate("day_close", b.get("local_date"), b, apply)


def decide(d, n, accept):
    with transaction(True) as db:
        versions = revisions(db, check_date(d))
        v = found(next((r for r in versions if r["revision"] == n), None))
        require(
            v["status"] == "proposed"
            and (not accept or current(versions)["revision"] == v["base_revision"])
        )
        db.update(
            "til_revisions",
            v["id"],
            status="accepted" if accept else "rejected",
            decided_at=now(),
        )
        return db.get("til_revisions", v["id"])


def listing(start, end, cursor, limit):
    with transaction() as db:
        return page(
            db.rows(
                """select t.*, (select group_concat(channel||'='||status) from publications where til_revision_id=t.id) publication_state from til_revisions t where status='accepted' and revision=(select max(revision) from til_revisions where local_date=t.local_date and status='accepted') and local_date between ? and ? order by local_date desc""",
                check_date(start),
                check_date(end),
            ),
            cursor,
            limit,
        )


def reasons(db, r):
    flags = risks(
        r["markdown"],
        events(db, r["local_date"], r["timezone"]),
        json.loads(r["exclusions_json"]),
    )
    if any(e["invalidated_at"] for e in notes.refs(db, r["id"])):
        flags.append("재생성 필요")
    return flags


def detail(d):
    with transaction() as db:
        versions = changes.enrich(db, revisions(db, check_date(d)))
        v = current(versions)
        for r in versions:
            r["publications"] = db.rows(
                "select * from publications where til_revision_id=?", r["id"]
            )
        rows = events(db, d, v["timezone"] if v else db.settings()["timezone"])
        items = [
            dict(
                id=r["id"],
                label=LABELS[r["type"]]
                + " · "
                + datetime.fromisoformat(r["created_at"])
                .astimezone(ZoneInfo(db.settings()["timezone"]))
                .strftime("%H:%M")
                + " "
                + clean(r.get("content", ""))[:36],
            )
            for r in rows
            if r.get("include_in_export", True)
        ]
        return dict(
            current=v,
            revisions=versions,
            items=items,
            blocked=reasons(db, v) if v else [],
        )


def velog(d):
    data = detail(d)
    v = found(data["current"])
    require(not data["blocked"])
    return dict(title=v["title"], tags=json.loads(v["tags_json"]), body=v["markdown"])


def linked_dates(db, cid):
    return db.rows(
        """select distinct t.local_date from til_revisions t join derived_evidence e on t.id=e.doc_id
    where t.status='accepted' and t.generator!='mock' and t.revision=(select max(revision) from til_revisions where local_date=t.local_date and status='accepted') and e.invalidated_at is null and (
    (e.ref_type='practice' and e.ref_id in (select practice_id from practice_concepts where concept_id=?)) or
    (e.ref_type='message' and e.ref_id in (select m.id from session_messages m join session_concepts c on m.session_id=c.session_id where c.concept_id=?)) or
    (e.ref_type='attempt' and e.ref_id in (select a.id from attempts a join questions q on q.id=a.question_id where not a.is_mock and q.concept_id=?)))
    order by t.local_date desc""",
        cid,
        cid,
        cid,
    )


def state(db, d):
    versions = revisions(db, d)
    v = current(versions)
    close = db.one("select result from daily_closes where local_date=?", d)
    return dict(
        revision=v["revision"] if v else None,
        proposed=bool(versions and versions[0]["status"] == "proposed"),
        stale=bool(v and any(e["invalidated_at"] for e in notes.refs(db, v["id"]))),
        closed=close and close["result"],
    )
