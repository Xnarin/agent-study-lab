import hashlib
import re
from urllib.parse import urlsplit

from backend.app.db.cards import create_card
from backend.app.db.seed import load_question
from backend.app.db.store import transaction, uid
from backend.app.domain.enums import VALUES
from backend.app.services.base import page, require, valid, visible
from backend.app.services.changes import invalidate

MAX = 1_000_000


def text(v):
    valid(
        isinstance(v, str)
        and bool(v.strip())
        and "\x00" not in v
        and len(v.encode()) <= MAX
    )
    return v.strip()


def fields(data, keys):
    valid(not set(data) - set(keys.split()) - {"request_id"})
    return {
        k: text(v) if v is not None else None
        for k, v in data.items()
        if k != "request_id"
    }


def url(v):
    try:
        parsed = urlsplit(v)
        valid(
            parsed.scheme in ("http", "https")
            and parsed.hostname
            and not parsed.username
            and not parsed.password
        )
    except ValueError:
        valid(False)


def owner(db, table, id):
    valid(isinstance(id, str))
    return visible(db, table, id)


def attachments(db, key, id):
    return db.rows(
        f"select id,title,kind,file_name,session_id,verification,include_in_export from artifacts where {key}=? order by created_at",
        id,
    )


def listing(projects, kind, cursor, limit):
    with transaction() as db:
        if projects:
            rows = db.rows("select * from projects order by created_at desc")
        else:
            valid(not kind or kind in VALUES["practice_kind"])
            rows = db.rows(
                "select * from practice_records where not is_mock and (?='' or kind=?) order by created_at desc",
                kind,
                kind,
            )
        result = page(rows, cursor, limit)
        for r in result["items"]:
            r["artifacts"] = attachments(
                db, "project_id" if projects else "practice_id", r["id"]
            )
            if not projects:
                r["concept_ids"] = [
                    x["concept_id"]
                    for x in db.rows(
                        "select concept_id from practice_concepts where practice_id=?",
                        r["id"],
                    )
                ]
        return result


def project(data, id=None):
    archived = data.pop("archived", None)
    args = fields(data, "name description_ko user_role_ko repo_ref")
    if archived is not None:
        valid(isinstance(archived, bool))
        args["archived"] = archived
    if "name" in args or not id:
        text(args.get("name"))
    ref = args.get("repo_ref")
    if ref and any(c in ref for c in "/\\:"):
        url(ref)
    valid(ref not in (".", ".."))
    with transaction(True) as db:
        if id:
            visible(db, "projects", id)
            db.update("projects", id, **args)
        else:
            id = db.put("projects", id=uid("prj"), **args)
        return db.get("projects", id)


def practice(data, id=None):
    ids = data.pop("concept_ids", None)
    with transaction(True) as db:
        old = visible(db, "practice_records", id) if id else {}
        kind = old["kind"] if id else data.pop("kind", None)
        valid(kind in VALUES["practice_kind"])
        lab = kind == "lab"
        args = fields(
            data,
            "title environment_ko reflection_ko "
            + (
                "hypothesis_ko expected_ko actual_ko outcome"
                if lab
                else "platform problem_url judge_result"
            )
            + ("" if id else " session_id project_id question_id"),
        )
        text(args.get("title", old.get("title")))
        key = "outcome" if lab else "judge_result"
        if args.get(key) is not None:
            valid(args[key] in VALUES["lab_outcome" if lab else key])
        if args.get("problem_url"):
            url(args["problem_url"])
        for k, t in [
            ("project_id", "projects"),
            ("session_id", "study_sessions"),
            ("question_id", "questions"),
        ]:
            if args.get(k):
                owner(db, t, args[k])
        if id:
            db.update("practice_records", id, **args)
            invalidate(db, "practice", id)
        else:
            id = db.put(
                "practice_records",
                id=uid("prc"),
                kind=kind,
                verification="user_reported",
                is_mock=False,
                **args,
            )
        if ids is not None:
            valid(isinstance(ids, list) and all(isinstance(c, str) for c in ids))
            db.execute("delete from practice_concepts where practice_id=?", id)
            for cid in set(ids):
                owner(db, "concepts", cid)
                db.put("practice_concepts", practice_id=id, concept_id=cid)
        return db.get("practice_records", id)


def remove(id, confirm):
    valid(confirm)
    with transaction(True) as db:
        visible(db, "practice_records", id)
        invalidate(db, "practice", id)
        db.execute("delete from practice_records where id=?", id)
        return dict(deleted=True)


def artifact(data, file_name=None):
    include = data.pop("include_in_export", False)
    valid(isinstance(include, bool))
    if file_name is not None:
        valid(
            isinstance(file_name, str)
            and file_name == file_name.rstrip(" .").strip()
            and not re.search(
                r"[/\\:\x00-\x1f]|^\.env|^id_|credentials|\.sqlite|\.(pem|key|db|lnk)$",
                file_name,
                re.I,
            )
        )
        text(file_name)
    content = data.pop("content_text", None)
    text(content)
    valid(not re.search(r"[\x01-\x08\x0b\x0e-\x1f]", content))
    args = fields(data, "kind title session_id practice_id project_id")
    text(args.get("title"))
    valid(args.get("kind") in VALUES["artifact_kind"])
    with transaction(True) as db:
        links = [
            (k, t)
            for k, t in [
                ("project_id", "projects"),
                ("session_id", "study_sessions"),
                ("practice_id", "practice_records"),
            ]
            if args.get(k)
        ]
        valid(links)
        for k, t in links:
            owner(db, t, args[k])
        id = db.put(
            "artifacts",
            id=uid("art"),
            file_name=file_name,
            content_text=content,
            content_hash=hashlib.sha256(content.encode()).hexdigest(),
            verification="user_submitted",
            include_in_export=include,
            **args,
        )
        if args.get("practice_id") and args["kind"] in ("output", "solution", "code"):
            db.update(
                "practice_records", args["practice_id"], verification="user_submitted"
            )
            invalidate(db, "practice", args["practice_id"])
        return db.get("artifacts", id)


def get_artifact(id):
    with transaction() as db:
        return visible(db, "artifacts", id)


def question(b):
    valid(b.get("confirmed") is True)
    with transaction(True) as db:
        a = owner(db, "practice_records", b.get("practice_id"))
        require(a["kind"] == "coding" and a["reflection_ko"])
        cid = text(b.get("concept_id"))
        valid(
            db.one(
                "select * from practice_concepts where practice_id=? and concept_id=?",
                a["id"],
                cid,
            )
        )
        oid = text(b.get("objective_id"))
        valid(owner(db, "concept_objectives", oid)["concept_id"] == cid)
        key = cid + ".q." + uid("user").lower()
        answer = text(b.get("expected_answer_ko", a["reflection_ko"]))
        load_question(
            db,
            cid,
            "user",
            dict(
                key=key,
                task_type="explanation",
                content_version=1,
                prompt_ko=text(b.get("prompt_ko")),
                expected_answer_ko=answer,
                rubric=[dict(objective=oid, expected=[answer])],
                card=True,
                review_default=False,
                practice=False,
                transfer=False,
                objectives=[oid],
            ),
        )
        q = db.get("questions", key + "@1")
        q["card_id"] = create_card(db, q)
        return q
