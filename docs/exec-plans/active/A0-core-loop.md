# Build a local learning loop
Phase A0 · Started 2026-12-16 · active on impl/a0

## Purpose / Big Picture
Study from Today, submit evidence once and revisit it in History, concept notes and Review (R-GEN-01, F02, F04, F06–09, F18).

## Progress
- [x] 08:12Z 2026-12-16 clean main → impl/a0, checked tools
- [x] 2026-12-16 08:19Z Scaffold — setup/check/test/e2e passed (4 pytest, 1 browser)
- [x] 2026-12-16 08:22Z Schema — migrate, seed and 8 pytest passed on disposable SQLite
- [x] 2026-12-16 08:24Z Sessions — 10 pytest and mypy passed. Restart browser flow and finish/rating replay remain for later milestones.
- [x] 2026-12-16 08:27Z Assessment — API and domain checks passed. Fixed internal domain import after boundary test. Labels in UI still to verify.
- [x] 2026-12-16 08:28Z Finish — pytest notes and evidence passed after using JSON arrays for evidence hashes.
- [x] 2026-12-16 08:30Z Review — scheduler failure rollback, card replacement and 2 browser checks passed. R-LRN-12 exception above.
- [x] 2026-12-16 08:34Z Today and History — check, view tests and Chromium Today/History fork flow passed. All 24 routes matched.
- [ ] Exit

## Surprises & Discoveries
Acceptance table also includes AT-04, AT-18, AT-26, AT-59.

## Decision Log
2026-12-16 Codex — R-LRN-12 same-minute spreading blocked. fsrs 6.3.4 Card() uses current UTC; propose accepting simultaneous new cards or specifying an offset. No invented ratings. R-DATA-06 and unique review_cards.question_key conflict for simultaneous Mock and real cards. Reserve canonical cards for real data and defer overlapping Mock creation pending a scoped unique index decision. R-DATA-06 tables without is_mock use parent links and generator. Playwright install automatically cleared shared v1234 cache before isolation. All harness installs now use .venv/browsers.
2026-12-16 Codex — serve built Vite assets for both launch modes to exercise same-origin handling. Use Python Playwright with pytest to share DB fixtures.

## Outcomes & Retrospective
Pending.

## Context and Orientation
HARNESS §2,4,6 governs scripts/dev.py and tests. ARCHITECTURE §2 maps backend/app. Use DATA_MODEL, API and STATES_AND_ENUMS for contract tests.

## Plan of Work
IMPLEMENTATION_PLAN §2 steps 1–8 in sequence. Smoke → migrated seed → saved turns → verdicts → linked notes → scheduled cards → Korean pages → browser flows.

## Concrete Steps
Run python scripts/dev.py with setup, migrate, seed, test, check, e2e. Expect exit 0. Launch start for manual inspection.

## Validation and Acceptance
Track all A0 rows in ACCEPTANCE_TESTS via pytest markers. Inspect Today, Study, History, concept and Review on disposable data.

## Idempotence and Recovery
Re-run Alembic upgrade and transactional seed on same file. Retry interrupted streams explicitly with new request IDs. Never reset learner data.

## Artifacts and Notes
See milestone commits and progress.

## Interfaces and Dependencies
API §2 A0 rows. See AGENTS.md and lockfiles for versions.






### Screen plan (2026-12-16)
Ink #192f37, teal #00695d, paper #ffffff, margin #eff5f4, muted #526971. Malgun Gothic and system sans, left aligned. [library | focus page | optional context] over [card grid] for uninterrupted reading. Avoid calendar widgets and decorative stats. One strong accent on the learning action, notebook margin for evidence.


