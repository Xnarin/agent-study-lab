# Agent Study Lab — instructions for coding agents

A local, single-user learning workspace (Korean UI) for AI-engineering job preparation. Spec version v4.1. This file is a map: rules live in `docs/`, data in `seeds/` and `evals/`.

## Start here
1. Read `docs/INDEX.md` §5 and only the documents your task needs. Do not read every document every time.
2. For phase work or any multi-subsystem task, create or continue an ExecPlan (`docs/PLANS.md`) in `docs/exec-plans/active/` and keep it current.
3. Current phase order: A0 → A1 → B → C (`docs/IMPLEMENTATION_PLAN.md`). The Native ChatGPT track runs in parallel and never blocks a phase.

## Non-negotiables (details in the linked owner docs)
- One canonical SQLite record; everything else is derived. AI-written text is never the learner's answer or achievement. (`REQUIREMENTS.md` R-GEN-01, R-GEN-08)
- Free study stays free: no forced quiz or form; answers are explicit submissions; evaluation only at trigger points. (`AI_TUTOR.md` §1, §5.1)
- Offline never fabricates AI output. Mock is always marked and excluded from real views. No paid API, ever, and no automatic fallback to one. (R-PROV-02, R-GEN-04, R-GEN-06)
- The in-app tutor has no tools: it cannot run commands, write the DB, read files, fetch URLs, publish or touch secrets. (`AI_TUTOR.md` §8)
- Persist the learner's input before any provider call; idempotent requests where listed. (`API.md`)
- Never invent curriculum content, IDs, enum values or sources: use `seeds/` and `docs/STATES_AND_ENUMS.md`.
- Git publishing only through the procedure in `docs/INTEGRATIONS.md` §2.3; no blanket staging, force push or hard reset.

## Spec change policy
- Product requirements, data model, API, enums, states, learning rules, seeds and eval labels are owned by the user. Do not change them on your own.
- If documents conflict or something is ambiguous: stop that part, record it in the ExecPlan Decision Log, finish the rest, and report with a concrete proposal.
- You may edit, without asking: this file's Repository layout / Commands / Pinned versions sections, ExecPlans, `docs/exec-plans/tech-debt-tracker.md`, code, tests, scripts — but weakening `scripts/check_spec.py` or architecture tests needs approval.
- After any approved spec change, `python scripts/check_spec.py` must pass in the same commit.

## Autonomy and limits (full list: `docs/HARNESS.md` §7)
Work end to end without asking for routine steps: implement, run tests, read failures, fix, re-run. Ask first for: normative doc/seed/label changes, new infrastructure, anything touching real accounts or remotes (Native sign-in, real model calls, `git push`, publishing), deleting work you did not create. Never use paid APIs, handle secrets, disable checks or fabricate results.

## Done means (full: `docs/HARNESS.md` §8)
The behavior works in the running app; tests for the touched AT IDs pass; `python scripts/dev.py check` and `test` pass (and `e2e` for UI/flow changes); you looked at changed screens yourself; the report lists changed files, commands with results, AT IDs, deviations, U-IDs touched and remaining work.

## When something keeps going wrong
Fix the environment, not this prompt: add a failing test, sharpen a check message, add a script or fixture, or propose a spec fix (`docs/HARNESS.md` §9).

## Repository layout
```
docs/            specification (start at docs/INDEX.md)
docs/exec-plans/ active/ completed/ tech-debt-tracker.md
seeds/           curriculum.yaml, sources.yaml, concepts/<concept_id>.yaml
evals/           grading/cases.yaml, tutor/cases.yaml (reports/ is gitignored)
scripts/         check_spec.py, dev.py (locked local runner)
review/          review notes (informative, not instructions)
backend/app/ FastAPI, domain, db, services, providers, api
frontend/src/ React UI (visual rules: DESIGN.md; read it before any UI change)
DESIGN.md      design system: palette, type, motion, reading surfaces, components
tests/ pytest and browser.py (Playwright)
```

## Commands
Only commands that have actually been run belong here. The contract is in `docs/HARNESS.md` §2.
```
python scripts/check_spec.py        # spec/seed/eval integrity (needs Python 3.11+ and PyYAML)
```
Run python scripts/dev.py with start (Vite build, migrate, seed and serve Offline on 127.0.0.1:8877), dev (same with Mock allowed via ASL_PROVIDER=mock), migrate (Alembic upgrade), seed (migrate and reload YAML), setup (pip requirements.lock, npm ci, project-local Chromium), check (spec, Ruff, mypy, tsc, Prettier, architecture and coverage), test (pytest), e2e (Vite build and pytest Playwright).

Mock-only evaluation reports are written under evals/reports/ using a temporary DB.
```
python scripts/dev.py eval grading --provider mock
python scripts/dev.py eval tutor --provider mock
```
The dev-only ASL_MOCK_VERIFIED=1 and ASL_MOCK_BUDGET simulate verified status and daily limits on Mock sessions. They never enable Native. ASL_PORT overrides 8877.

## Pinned versions
Windows 11, Python 3.14.6, Node 24.18.0, npm 11.16.0. SQLite 3.50.4 FTS5 trigram OK, WinVaultKeyring available, Korean workspace path OK, Git 2.55.0, gh 2.96.0 present.
FastAPI 0.168.1, SQLAlchemy 2.1.10, Alembic 1.20.1, fsrs 6.3.4, Playwright 1.66.0, Ruff 0.17.7, mypy 2.4.1, React 19.3.1, TypeScript 7.0.2, Vite 8.4.4, Prettier 3.10.3, Mermaid 12.4.1 (loaded only when a diagram block appears). Full pins in requirements.lock and frontend/package-lock.json.
