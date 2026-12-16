import os
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from backend.app.db.seed import read
from backend.app.db.store import encode, now, transaction
from backend.app.domain.evidence import derive
from backend.app.services import assessment, notes, reviews, til
from backend.app.services.base import day, dev, page, provider, valid, visible


def settings(changes=None):
    from backend.app.services import publish

    with transaction(changes is not None) as db:
        if changes is not None:
            valid(
                set(changes)
                <= {
                    "timezone",
                    "default_time_budget_minutes",
                    "provider",
                    "self_assessment_prompt",
                    *publish.DEFAULTS,
                }
            )
            publish.validate(changes)
            if "timezone" in changes:
                try:
                    ZoneInfo(changes["timezone"])
                except TypeError, ValueError, ZoneInfoNotFoundError:
                    valid(False)
            valid(changes.get("default_time_budget_minutes", 25) in (25, 50, 90))
            valid(isinstance(changes.get("self_assessment_prompt", True), bool))
            kind = changes.get("provider", "offline")
            valid(kind in ("offline", "bridge") or (kind == "mock" and dev()))
            for k, v in changes.items():
                db.put("settings", conflict="key", key=k, value_json=encode(v))
        return dict(
            db.settings(),
            mock_enabled=dev(),
            provider_locked=dev() and bool(os.getenv("ASL_PROVIDER")),
            provider=provider(db),
        )


def providers():
    return [
        dict(
            kind=k,
            available=available,
            verified=available,
            reason=None if available else reason,
        )
        for k, available, reason in [
            ("offline", True, None),
            ("mock", dev(), "개발 환경 전용"),
            ("native", False, "미검증"),
            ("bridge", True, None),
        ]
    ]


def history(db, mock=False, cid=None):
    tz = db.settings()["timezone"]
    rows = db.rows(
        """select s.*,c.title_ko from study_sessions s left join concepts c on c.id=s.primary_concept_id
    where (not s.is_mock or ?) and (? is null or exists(select 1 from session_concepts where session_id=s.id and concept_id=?))
    order by s.started_at desc""",
        mock and dev(),
        cid,
        cid,
    )
    for r in rows:
        r["date"] = day(r["started_at"], tz)
    return rows


def sessions(cursor, limit, mock, cid, mode, start, to):
    with transaction() as db:
        return page(
            [
                x
                for x in history(db, mock, cid)
                if (not mode or x["mode"] == mode)
                and x["date"] >= start
                and (not to or x["date"] <= to)
            ],
            cursor,
            limit,
        )


def catalog(db):
    rows = db.rows(
        """select c.*,t.enabled,t.title_ko track,coalesce(priority_override,priority) effective from concepts c join tracks t on track_id=t.id where not archived order by t.ordinal,c.ordinal"""
    )
    studied = {
        r["concept_id"]
        for r in db.rows(
            "select concept_id from session_concepts join study_sessions on session_id=id where status='completed' and not is_mock"
        )
    }
    missing: dict[str, list[str]] = {}
    for r in db.rows(
        "select source_id,target_id,title_ko from concept_edges join concepts on id=source_id where kind='prerequisite' and not archived"
    ):
        if r["source_id"] not in studied:
            missing.setdefault(r["target_id"], []).append(r["title_ko"])
    for r in rows:
        r["studied"] = r["id"] in studied
        r["missing"] = missing.get(r["id"], [])
    return rows


def concepts(cursor, limit, track, q, include):
    with transaction() as db:
        return page(
            [
                dict(**r, evidence=evidence(db, r["id"])[0])
                if include == "evidence"
                else r
                for r in catalog(db)
                if (not track or track == r["track_id"])
                and q.casefold()
                in " ".join(
                    r[k]
                    for k in (
                        "title_ko",
                        "title_en",
                        "aliases_json",
                        "user_aliases_json",
                        "id",
                    )
                ).casefold()
            ],
            cursor,
            limit,
        )


def objectives(db, cid):
    return db.rows(
        "select * from concept_objectives where concept_id=? and not archived order by ordinal",
        cid,
    )


def evidence(db, cid):
    attempts = [
        assessment.detail(db, a["id"])
        for a in db.rows(
            "select a.id from attempts a join questions q on a.question_id=q.id where concept_id=? and not a.is_mock order by a.created_at",
            cid,
        )
    ]
    required = {o["id"] for o in objectives(db, cid) if o["required"]}
    submitted = db.one(
        "select p.id from practice_records p join practice_concepts pc on p.id=pc.practice_id where not p.is_mock and pc.concept_id=? and verification='user_submitted' and (outcome='matched' or judge_result='accepted')",
        cid,
    )
    return derive(required, attempts, bool(submitted)), attempts


def concept(cid):
    from backend.app.services import changes

    with transaction() as db:
        c = visible(db, "concepts", cid)
        ev, attempts = evidence(db, cid)
        rows = history(db, cid=cid)
        prior = db.one(
            "select markdown from session_summaries join study_sessions s on session_id=s.id where primary_concept_id=? and not is_mock order by ended_at desc",
            cid,
        )
        return dict(
            **c,
            links=db.rows(
                "select c.id,c.title_ko,e.kind,e.source_id from concept_edges e join concepts c on c.id=case when e.target_id=? then e.source_id else e.target_id end where e.source_id=? or e.target_id=?",
                cid,
                cid,
                cid,
            ),
            objectives=objectives(db, cid),
            prior=prior,
            sessions=rows,
            labs=db.rows(
                "select p.id,p.title,p.verification from practice_records p join practice_concepts pc on p.id=pc.practice_id where not p.is_mock and pc.concept_id=?",
                cid,
            ),
            artifacts=db.rows(
                "select a.id,a.title from artifacts a where a.practice_id in (select practice_id from practice_concepts where concept_id=?) or a.session_id in (select session_id from session_concepts where concept_id=?)",
                cid,
                cid,
            ),
            evidence=ev,
            attempts=attempts[::-1],
            notes=changes.enrich(db, notes.revisions(db, cid)),
            misconceptions=db.rows(
                "select * from misconceptions where concept_id=?", cid
            ),
            sources=db.rows(
                "select * from sources join concept_sources on source_id=id where concept_id=?",
                cid,
            ),
            cards=changes.cards(db, cid),
            til_dates=til.linked_dates(db, cid),
        )


def source(id):
    with transaction() as db:
        return visible(db, "sources", id)


def recommend(db):
    choices = {r["id"]: r for r in catalog(db) if r["enabled"]}
    attempted = {
        r["concept_id"]
        for r in db.rows(
            "select distinct concept_id from questions join attempts a on question_id=questions.id where not a.is_mock"
        )
    }
    for cid, r in choices.items():
        if r["effective"] == "P0" and cid in attempted:
            ev, _ = evidence(db, cid)
            if ev["needs_review"] and ev["failures"] >= 2:
                return r, "최근 독립 답변 2회 부족"
    for i, cid in enumerate(read(Path("seeds/curriculum.yaml"))["start_sequence"], 1):
        if cid in choices and not choices[cid]["studied"]:
            return choices[cid], f"처음 시작 순서 {i}번째"
    for r in sorted(choices.values(), key=lambda r: r["effective"]):
        if not r["studied"] and not r["missing"]:
            return r, "선행 개념 학습 완료"
    return None, None


def today(budget):
    with transaction() as db:
        if budget is None:
            budget = db.settings()["default_time_budget_minutes"]
        valid(budget in (25, 50, 90))
        recent = history(db)
        resume = max(
            (s for s in recent if s["status"] != "completed"),
            key=lambda s: s["updated_at"],
            default=None,
        )
        rec, reason = recommend(db)
        if rec:
            rec.update(reason=reason, objectives=objectives(db, rec["id"]))
        due = reviews.due_rows(db)[: budget // 5]
        return dict(
            resume=resume,
            local_date=(today_date := day(now(), db.settings()["timezone"])),
            til=til.state(db, today_date),
            recent=recent[:3],
            recommendation=rec,
            due=due,
            minutes=len(due) * 2,
            budget=budget,
        )
