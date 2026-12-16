# Architecture

> v4.1 · 2026-12-16 · Normative · Owns: technology stack, module boundaries, runtime processes, persistence and search mechanics, limits, settings keys and defaults, security mechanics, platform notes.
> Endpoints: `API.md`. Tables: `DATA_MODEL.md`. Provider behavior: `AI_TUTOR.md`.

## 1. Stack
React + TypeScript + Vite (UI), FastAPI + Pydantic (API), SQLite + SQLAlchemy + Alembic (storage), py-fsrs (scheduling), pytest + Playwright (tests). Windows-first local app; macOS/Linux should work but are not a gate.

- **R-ARCH-01** · MUST · A0 · F16 — One launcher command starts the API server, which serves the built UI from the same origin on `127.0.0.1`. Development may run the Vite dev server behind an exact-origin proxy.
- **R-ARCH-02** · MUST · A0 · F16 — No Redis, Celery, Kubernetes, vector DB, message broker, separate worker process or multi-agent framework. Background work (daily close timer, B) runs in-process.
- **R-ARCH-03** · MUST · A0 · F16 — Exact dependency versions are pinned in lock files at scaffold time and recorded in `AGENTS.md` → Commands. Adding a runtime dependency needs a one-line reason in the phase report.

How the agent implements inside these rules (folder names, component libraries, state management, SQL style) is its own decision.

## 2. Module boundaries
```
backend/app/
  domain/      types, enums (from STATES_AND_ENUMS), pure rules: recommendation, levels, timing, assistance
  db/          SQLAlchemy models, migrations, repositories
  services/    sessions, turns, assessment, review, notes, intake, search, til, publish
  providers/   native, bridge, offline, mock  (the only place that talks to a model)
  integrations/ git (B), credential store
  api/         FastAPI routers (thin: validation + service call)
frontend/      React app
seeds/ evals/  data (read-only at runtime except seed loading into the DB)
```
- **R-ARCH-04** · MUST · A0 · F24 — Dependencies point one way: `api → services → (domain, db, providers, integrations)`; `domain` imports nothing from the app; `providers` never import `db` or `services`; only `integrations/git` may start subprocesses; only `providers/native`, the auth adapter and (C) a source link checker in `integrations/sources` may make outbound network calls. Enforced by architecture tests (`HARNESS.md` §4).
- **R-ARCH-05** · MUST · A0 · F24 — Providers implement one interface: `status()`, `run_turn(context, request_id) → stream of text`, `run_structured(kind, input) → validated object | provider_error`, `cancel(request_id)` where supported. Bridge implements `create_packet` / `parse_import` instead of network calls. Validation and persistence are provider-independent.

## 3. Turns and AI calls
- **R-ARCH-06** · MUST · A0 · F09 — A turn follows `API.md` §3: user message committed first; provider call outside any DB transaction; assistant message committed only on the final event; unfinished turns become `interrupted` at startup.
- **R-ARCH-07** · MUST · A0 · F09 — Session finish runs in one transaction after any AI generation calls have completed or failed: summary revision, note revisions, cards, `derived_evidence`, status change. Re-sending finish returns the stored result.
- **R-ARCH-08** · SHOULD · A1 · F24 — Native timeouts: 60 s without output for `turn`, 120 s for structured calls *(defaults)*; cancel on timeout and record `timeout`.

## 4. Persistence and search
- **R-ARCH-09** · MUST · A0 · F16 — SQLite with foreign keys, WAL, busy timeout 5 s, transactional migrations. The DB path is configurable by environment variable so tests use a temporary file.
- **R-ARCH-10** · MUST · A1 · F29 — Search uses parameterized `LIKE`/`instr` over NFC-normalized text with escaped wildcards and lower-cased ASCII; no tokenizer needed for 1–2 character Korean terms. FTS5 trigram is optional (C) and only after testing the bundled SQLite (U-SQL-01).
- **R-ARCH-11** · MUST · C · F16 — Backups use the SQLite online backup API, never a file copy of a live WAL database.

## 5. Limits *(defaults)*
| Limit | Value |
|---|---|
| message body | 20,000 characters |
| intake raw payload | 1 MB |
| selected file (B) | 1 MB, text files only; deny names matching `.env*`, `*.pem`, `*.key`, `id_*`, `*credentials*`, `*.sqlite*`, `*.db` |
| turn context recent messages | 20 messages or 12,000 characters |
| due cards per Today | R-LRN-01 |
| Git retries per revision | 3 user-triggered attempts before requiring settings verification |

## 6. Settings keys and defaults
Stored in the `settings` table (R-SET-01). Unknown keys are rejected.
| Key | Default | Phase |
|---|---|---|
| `timezone` | `Asia/Seoul` | A0 |
| `default_time_budget_minutes` | 25 | A0 |
| `provider` | `offline` | A0 |
| `mock_enabled` | false (true only in dev/test config) | A0 |
| `self_assessment_prompt` | true | A0 |
| `native_verified` | false (set only by the verification procedure) | A1 |
| `evaluate_review_answers` | true (only acts when Native is available) | A1 |
| `model_verdicts_trusted` | false (set only by a passing grading eval on reviewed labels, R-AI-13) | A1 |
| `daily_close_time` | `22:30` | B |
| `til_folder` | unset (TIL kept in DB until set) | B |
| `git_working_copy` | unset | B |
| `git_remote`, `git_branch` | unset | B |
| `git_publish_mode` | `local_only` | B |
| `domain_selected` | unset (Domain track disabled) | C |

## 7. Security mechanics
- **R-ARCH-12** · MUST · A0 · F16 — Bind `127.0.0.1` only. Reject requests whose `Host` is not `127.0.0.1:<port>`/`localhost:<port>` and state-changing requests whose `Origin` is not the app origin (DNS-rebinding defense). No wildcard CORS.
- **R-ARCH-13** · MUST · A1 · F16 — The launcher creates a random per-launch session token; the UI receives it from the served page; state-changing requests send it in a header (R-SEC-02).
- **R-ARCH-14** · MUST · A0 · F16 — Credentials use the OS credential store (Windows Credential Manager via `keyring`); logs redact `Authorization` headers and token-like strings.
- **R-ARCH-15** · MUST · A0 · F16 — Markdown is rendered with HTML disabled or sanitized; links open with `rel="noopener noreferrer"`; no script execution from content.

## 8. Platform notes (Windows)
Checked during A0 scaffold and recorded in `AGENTS.md`: Python and Node versions, bundled SQLite version and FTS5 trigram availability (U-SQL-01), `keyring` backend availability (U-WIN-01), path handling with non-ASCII user folders (this repository lives under a Korean user name), `git` and optional `gh` presence for B (U-GIT-01).
