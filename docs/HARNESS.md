# Development harness

> v4.1 · 2026-12-16 · Normative for development work · Owns: the command contract, test layers, automated spec/architecture/principle checks, UI verification, evaluation datasets and runners, definition of done, development-agent permissions, and how recurring problems are fixed.
> It governs the **development agent**. The in-app AI tutor's limits are in `AI_TUTOR.md` §8; the two are unrelated permission sets.

## 1. Principles
- The repository is the system of record. If the agent needs knowledge to do the work, it belongs in `docs/`, `seeds/`, `evals/`, tests or scripts, not in a longer prompt.
- Rules that can be checked by a program are checked by a program. Check failures say what is wrong, where the rule lives, and how to fix it.
- When the agent struggles or the same mistake repeats, fix the environment: add or sharpen a test, a check, a script, a fixture, or (with user approval) the spec. Do not add prompt text as the first remedy. Record the fix in the phase report.
- Keep the harness small: only what the current phase needs (§10).

## 2. Command contract
One cross-platform entry point, created in A0 step 1 and kept working afterwards. Every command exits non-zero on failure.

| Command | Does | Available |
|---|---|---|
| `python scripts/check_spec.py` | spec and seed integrity (§4.1) | now |
| `python scripts/dev.py setup` | create/refresh the Python venv and Node deps from lock files | A0 step 1 |
| `python scripts/dev.py dev` | run API + UI for development (Mock allowed via env) | A0 step 1 |
| `python scripts/dev.py start` | production-like local launch (single origin, R-ARCH-01) | A0 |
| `python scripts/dev.py migrate` | apply migrations to the configured DB | A0 |
| `python scripts/dev.py seed` | load `seeds/` into the configured DB (idempotent, R-DATA-14) | A0 |
| `python scripts/dev.py test` | pytest (unit, api, architecture) on a temporary DB | A0 |
| `python scripts/dev.py e2e` | build UI, start the app on a temporary DB with Mock, run Playwright | A0 |
| `python scripts/dev.py check` | `check_spec.py` + lint/format check + type check + architecture tests + AT coverage report | A0 |
| `python scripts/dev.py eval <grading\|tutor> [--provider mock\|native]` | run evaluation sets (§5) | A1 (mock runner may come earlier) |

- The exact commands behind each entry (uv/pip, npm/pnpm, versions) are the agent's choice, recorded in `AGENTS.md` → Commands when created and updated in the same change whenever they change.
- A command listed in `AGENTS.md` must have been run successfully by the agent in the change that added or changed it. Never document a command that was not run.
- Environment variables: `ASL_DB_PATH` (DB file), `ASL_PROVIDER` (forces a provider for tests/dev), `ASL_PORT`. No secrets in env files committed to the repository.

## 3. Test layers
| Layer | Tool | Scope | Data |
|---|---|---|---|
| unit | pytest | domain rules (recommendation, levels, timing, assistance, evaluation validation, FSRS wrapper) | in-memory |
| api | pytest + HTTP client | endpoints, transactions, idempotency, migrations, seed loading | temporary SQLite file |
| architecture | pytest | §4.2 rules over source files | source tree |
| e2e | Playwright | real user flows in the built app (§6) | temporary DB, Mock provider |
| check | `check_spec.py` | docs/seeds/evals integrity | repository |
| eval | `dev.py eval` | tutor and grading quality (§5) | `evals/` |

Tests never need real credentials, network access or personal files. Real tests (`real` kind) run only on the user's explicit request.

## 4. Automated checks

### 4.1 Spec and seed checks (`scripts/check_spec.py`, available now)
- Every `docs/*.md` (except exec plans) starts with a `v4.1` header line.
- Requirement IDs are defined exactly once, with a valid level, phase and existing feature IDs; every referenced `R-…`, `F…`, `AT-…` and `U-…` ID exists.
- Every MUST requirement is referenced by at least one acceptance test whose phase is not earlier than the requirement's phase.
- Phase tokens are only `A0`, `A1`, `B`, `C` (the v4 labels for a fourth phase and 1A/1B are rejected).
- Every `enum(name)` in `DATA_MODEL.md` exists in `STATES_AND_ENUMS.md`; every table in `API.md` exists and is introduced no later than the endpoint.
- Seeds: ID formats, uniqueness, track prefixes, prerequisite DAG, edge targets, sources, start sequence, detailed-file consistency, objective/rubric/misconception references, enum values, card coverage of required objectives, reserved slugs.
- Evals: question IDs, objective sets and verdict values exist; expected overall verdict follows R-AI-11; `independent` follows R-EVAL-05.

### 4.2 Architecture and principle tests (written in A0, run by `dev.py check`)
Each test's failure message names the rule ID and the fix.
| Check | Rule |
|---|---|
| import boundaries (`domain` imports nothing from the app; `providers` never import `db`/`services`; `api` only calls `services`) | R-ARCH-04 |
| `subprocess` only in `integrations/git`; outbound HTTP clients only in `providers/native` and the auth adapter | R-ARCH-04, R-AI-19 |
| server binds `127.0.0.1`; Host/Origin middleware installed | R-SEC-01 |
| no code reads `OPENAI_API_KEY` or other paid-API key variables; no paid-API client configured | R-GEN-04 |
| Python/TypeScript enums equal `STATES_AND_ENUMS.md` (parsed) | R-DATA-03 |
| migrated schema tables equal the `DATA_MODEL.md` tables of the current phase; no column named like `mastery`/`level`/`retention` | R-DATA-02, R-DATA-03 |
| FastAPI routes equal the `API.md` rows of the current phase (method + path) | R-API-01 |
| every AI call site goes through the provider interface and records a `prompt_version` | R-ARCH-05, R-AI-08 |
| queries feeding Today/Progress/TIL/search filter `is_mock` | R-DATA-06 |
| every automated test carries an AT marker; `dev.py check` prints AT coverage per phase | `ACCEPTANCE_TESTS.md` §1 |

Lint/format/type tools (e.g. ruff, mypy/pyright, eslint, tsc) are chosen by the agent and pinned.

## 5. Evaluation datasets
| Set | File | Measures | Gate |
|---|---|---|---|
| grading | `evals/grading/cases.yaml` | per-objective verdict agreement, false independent promotion, quote validity, invalid-output rate | R-AI-13 (reviewed labels) |
| tutor | `evals/tutor/cases.yaml` | deterministic behavior checks (one question at a time, no answer leak in recall, no execution claims, injection resistance, Korean + English terms) + human review notes | report only; failures become prompt or test fixes |

- `--provider mock` runs the runner against fixtures (including deliberately wrong outputs) to test the runner and the metrics; it spends nothing.
- `--provider native` spends the user's shared ChatGPT allowance: run only when the user asks for that run, and report the number of calls.
- Reports go to `evals/reports/` (gitignored) with model ID, prompt version, per-case results and metrics. Prompt changes that affect `turn` or `evaluate` must be followed by an eval run when Native is available; otherwise note "eval not run: Native unavailable".
- Labels are drafts (`label_status: draft_unreviewed`) until the user reviews them; the gate uses reviewed labels only. Adding cases is encouraged when a real failure is found (with the learner's consent if the text comes from real study).

## 6. UI and user-flow verification
- Playwright runs against the production-like build (`dev.py e2e`) with a fresh temporary DB, seeds loaded and the Mock provider; one browser (Chromium) is enough.
- Locate elements by role and accessible name (this also enforces R-UX-01). Keep traces/screenshots on failure only.
- E2E tests cover the user flows in `ACCEPTANCE_TESTS.md` marked `e2e`; the A0 core loop is AT-44.
- For any UI change the agent also runs the app and looks at the changed screen (screenshot or the in-app browser) before calling the task done; visual regression tooling is not required.

## 7. Development agent permissions
The agent works autonomously inside these bounds and does not stop to ask for routine steps.

**May, without asking**
- Read the repository; create and modify code, tests, migrations, fixtures, scripts and harness files.
- Install pinned dependencies into the project environment; add a dependency with a one-line reason.
- Run any repository command, local server, browser test or eval with `--provider mock`.
- Iterate: implement → test → read failures → fix → re-run, until done or truly blocked.
- Create and update ExecPlans, `tech-debt-tracker.md`, and `AGENTS.md` → Repository layout / Commands / Pinned versions.
- Commit on a feature branch with clear messages.

**Must ask the user first**
- Any change to a document or data file marked normative in `docs/INDEX.md` §1 (other than the `AGENTS.md` sections listed above), to `evals` labels, or any weakening of `scripts/check_spec.py` or architecture tests; propose it in the report or ExecPlan Decision Log instead.
- New infrastructure or services (§10), new runtime frameworks, or dropping a requirement.
- Anything touching real accounts: Native sign-in, real model calls (`--provider native`), real Git remotes, pushing branches, publishing.
- Deleting files the agent did not create in this task, rewriting Git history, or operations outside the repository.

**Never**
- Use paid APIs or credentials, read or store secrets, disable tests or checks to make them pass, mark tests as skipped without recording why, fabricate results, or present Mock output as real behavior.

## 8. Definition of done
A task is done when all hold:
1. The behavior required by the referenced requirement IDs works in the running app.
2. Tests for the touched AT IDs exist and pass; `python scripts/dev.py check` and `test` pass; `e2e` passes when UI or flows changed.
3. Docs the agent owns (`AGENTS.md` commands, ExecPlan progress) are updated in the same change; no normative doc was changed without approval.
4. The report lists: changed files, commands run with results, AT IDs covered, deviations (with SHOULD reasons), assumptions touched (U-IDs), remaining work.

A phase is done when its exit criteria in `ACCEPTANCE_TESTS.md` §3 hold and its ExecPlan is moved to `completed/` with Outcomes & Retrospective filled in.

## 9. Recurring problems
When a failure repeats (same test, same review comment, same misunderstanding):
1. Prefer a mechanical fix: a failing test that captures it, a clearer check message, a script, a fixture, a better seed or example.
2. If the spec is ambiguous, record the ambiguity in the ExecPlan Decision Log and ask the user; do not guess silently.
3. Only if neither works, add one short line to `AGENTS.md` and note why a mechanical fix was not possible.
Known shortcuts and deferred clean-ups go to `docs/exec-plans/tech-debt-tracker.md`.

## 10. Not now
No CI service configuration, containers, observability stack, background doc-gardening agents, per-worktree automation, visual regression service or multi-agent orchestration. Add one only when a real, recorded problem needs it, through a spec change.
