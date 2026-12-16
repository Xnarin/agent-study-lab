from pathlib import Path

import yaml

from backend.app.db.store import encode, transaction

DEFAULTS = dict(
    daily_close_time="22:30",
    git_publish_mode="local_only",
    til_folder=None,
    git_working_copy=None,
    git_remote=None,
    git_branch=None,
    native_verified=False,
    evaluate_review_answers=True,
    model_verdicts_trusted=False,
    timezone="Asia/Seoul",
    default_time_budget_minutes=25,
    provider="offline",
    mock_enabled=False,
    self_assessment_prompt=True,
)


def read(path):
    return yaml.safe_load(path.read_text(encoding="utf8"))


def template(cid, title):
    oid = cid + ".o.core"
    return dict(
        objectives=[
            dict(
                id=oid,
                description_ko=title
                + "을(를) 정의·동작 원리·사용 이유·한계 중심으로 자기 말로 설명할 수 있다",
                required=True,
            )
        ],
        questions=[
            dict(
                key=cid + ".q.explain",
                content_version=1,
                task_type="explanation",
                card=True,
                review_default=False,
                transfer=False,
                practice=False,
                objectives=[oid],
                prompt_ko=title
                + "을(를) 자기 말로 설명해 봐. 무엇이고, 어떻게 동작하며, 언제 쓰고, 어떤 한계가 있는지.",
                expected_answer_ko="상세 시드가 없는 개념입니다. 참고 자료나 튜터 설명과 비교해 스스로 점검하세요.",
                rubric=[
                    dict(
                        objective=oid,
                        expected=[
                            "정의",
                            "동작 원리",
                            "사용 이유/상황",
                            "한계 또는 대안",
                        ],
                    )
                ],
            )
        ],
    )


def load_question(db, cid, origin, q):
    key = q["key"]
    fields = dict(
        question_key=key,
        concept_id=cid,
        origin=origin,
        task_type=q["task_type"],
        prompt_ko=q["prompt_ko"],
        expected_answer_ko=q["expected_answer_ko"],
        rubric_json=encode(q["rubric"]),
        card_eligible=q["card"],
        review_default=q["review_default"],
        transfer=q["transfer"],
        practice=q["practice"],
        source_ids_json=encode(q.get("sources", [])),
        is_mock=False,
    )
    old = db.one(
        "select * from questions where question_key=? order by content_version desc",
        key,
    )
    version = q["content_version"]
    if old:
        changed = any(old[k] != v for k, v in fields.items())
        version = max(version, old["content_version"] + int(changed))
    qid = key + "@" + str(version)
    db.put("questions", conflict="ignore", id=qid, content_version=version, **fields)
    if (
        old
        and old["id"] != qid
        and db.one(
            "select id from review_cards where question_key=? and status='active'", key
        )
    ):
        from backend.app.db.cards import create_card

        create_card(db, db.get("questions", qid), replace=True)
    for oid in q["objectives"]:
        db.put(
            "question_objectives", conflict="ignore", question_id=qid, objective_id=oid
        )


def seed(root=Path("seeds")):
    curriculum = read(root / "curriculum.yaml")
    edges = []
    seen = set()
    objectives = set()
    with transaction(True) as db:
        for k, v in DEFAULTS.items():
            db.put("settings", conflict="ignore", key=k, value_json=encode(v))
        for s in read(root / "sources.yaml")["sources"]:
            db.put(
                "sources",
                conflict="id",
                id=s["id"],
                title=s["title"],
                url=s["url"],
                provenance=s["provenance"],
                origin="seed",
                link_checked_at=str(s["link_checked"]) + "T00:00:00+00:00",
            )
        for i, t in enumerate(curriculum["tracks"]):
            db.put(
                "tracks",
                conflict="id",
                id=t["id"],
                ordinal=i,
                title_ko=t["title_ko"],
                title_en=t["title_en"],
                enabled=t["enabled"],
            )
            for j, c in enumerate(t["concepts"]):
                cid = c["id"]
                seen.add(cid)
                detailed = c.get("detailed")
                origin = "seed" if detailed else "template"
                d = (
                    read(root / "concepts" / (cid + ".yaml"))
                    if detailed
                    else template(cid, c["ko"])
                )
                detail = {k: v for k, v in d.items() if k.endswith("_ko")}
                db.put(
                    "concepts",
                    conflict="id",
                    id=cid,
                    track_id=t["id"],
                    title_ko=c["ko"],
                    title_en=c["en"],
                    aliases_json=encode(c.get("aliases", [])),
                    priority=c["priority"],
                    estimated_minutes=c["minutes"],
                    ordinal=j,
                    detail_level="detailed" if detailed else "outline",
                    detail_json=encode(detail) if detail else None,
                    origin="seed",
                    seed_version=curriculum["seed_version"],
                    archived=(db.get("concepts", cid) or {}).get("archived", False),
                )
                for n, o in enumerate(d["objectives"]):
                    objectives.add(o["id"])
                    db.put(
                        "concept_objectives",
                        conflict="id",
                        concept_id=cid,
                        ordinal=n,
                        archived=False,
                        origin=origin,
                        **o,
                    )
                for m in d.get("misconceptions", []):
                    db.put(
                        "misconceptions",
                        conflict="id",
                        concept_id=cid,
                        objective_ids_json=encode(m.pop("objectives")),
                        **m,
                    )
                for sid in d.get("sources", t.get("sources", [])):
                    db.put(
                        "concept_sources",
                        conflict="ignore",
                        concept_id=cid,
                        source_id=sid,
                    )
                for q in d["questions"]:
                    load_question(db, cid, origin, q)
                for k, kind in [("prereq", "prerequisite"), ("related", "related")]:
                    for src in c.get(k, []):
                        edges.append((src, cid, kind))
        for src, target, kind in edges:
            if src in seen:
                db.put(
                    "concept_edges",
                    conflict="ignore",
                    source_id=src,
                    target_id=target,
                    kind=kind,
                )
        for table, ids in [("concepts", seen), ("concept_objectives", objectives)]:
            extra = (
                "and concept_id in (select id from concepts where origin='seed')"
                if table == "concept_objectives"
                else ""
            )
            for row in db.rows(
                f"select id from {table} where origin in ('seed','template') and archived=0 {extra}"
            ):
                if row["id"] not in ids:
                    db.update(table, row["id"], archived=True)
