# Architecture and API

React + TypeScript + Vite UI, FastAPI + Pydantic, SQLite + SQLAlchemy + Alembic, Py-FSRS, pytest + Playwright. Windows local-first; prefer a single launcher for local server and built UI (same origin). Development may use Vite proxy with exact allowed origin. No Redis/Celery/Kubernetes/vector DB/multi-agent required. Use simple Python orchestration; LangGraph only if real complexity warrants it.

```
UI → FastAPI → Session / Curriculum / Assessment / Review services
                  ↓             ↓             ↓
             SQLite originals → Notes / Search / Progress projections
                  ↓
             Daily TIL → local Markdown → dedicated git CLI repo
                  ↑
         Tutor service → Provider (Bridge / Offline / Mock / official SIWC)
```

A session has mode and `active/paused/completed/abandoned`, not a rigid seven-step workflow. Optional phase label is display only. One active turn per session; use version + client request UUID. Store user message transactionally before external request. State version checked on conflicting writes. Provider streams outside DB transaction; server commits assistant message and validated proposals only when full completion is confirmed. Incomplete text can be retained labeled incomplete. Reconnect fetches persisted result; duplicate request returns prior result/status. If process dies mid-turn mark interrupted and offer retry; do not regenerate user message. A separate explicit retry creates a new model attempt linked to original input. Session completion idempotent by session ID and evidence version; no duplicated notes/cards.

Provider interface: `status`, `list_models`, `stream_turn(context, model, request_id)`, `cancel_turn` where supported. Bridge uses `create_packet/import_packet` instead of network inference; Offline static seeds and existing cards; Mock never production evidence. Provider errors typed (`not_connected`, `not_entitled`, `quota`, `network`, `invalid_output`, `interrupted`). Separate auth adapter owns official credential handling. Model output validation and scheduling are provider-independent. Direct response streaming through SSE preferred; do not expose credentials to browser. Use no unsupported API fields; consult current official docs before implementing.

## Local persistence and search
Foreign keys on; WAL when appropriate, busy timeout, short transactions; use transactional migrations. Backup via SQLite backup API (not copying active WAL DB alone). Store UTC, derive KST date using timezone-aware functions. Source of truth is normalized domain records; derived note/index/TIL never replace evidence. Initial parameterized literal `LIKE` or `instr` with escaped wildcards and normalized Unicode NFC/case-insensitive English; for larger data FTS5 trigram optional, fallback for <3 character Korean queries and missing tokenizer. Test actual runtime capability. Search must update on edit/delete and navigate by stable IDs. No semantic search needed initially.

## API contract (JSON unless noted)
| Method / path | Function |
|---|---|
| GET /api/today | time budget, due list, resume, recommendation and reason, TIL status |
| GET /api/concepts | filterable roadmap, derived evidence counts |
| GET/PATCH /api/concepts/{id} | concept detail / edit priority, aliases, objectives |
| POST /api/sessions | mode, optional concept/project, request_id → session |
| GET /api/sessions | dated paginated history |
| GET /api/sessions/{id} | complete transcript, pending turn, context metadata |
| POST /api/sessions/{id}/turns | message, request_id, expected_version → accepted turn; optional SSE |
| GET /api/sessions/{id}/turns/{request_id} | reconnect/poll status and result |
| POST /api/sessions/{id}/actions | pause/resume/hint/reveal/mode change, version and request_id |
| POST /api/sessions/{id}/finish | idempotent close, note/card state (pending allowed) |
| POST /api/attempts | explicit response to stored question / offline or review answer |
| PATCH /api/attempts/{id}/assessment | manual verdict correction with reason, preserve original |
| GET /api/reviews/due | fixed active cards, do not expose answer before reveal |
| POST /api/reviews/{id}/reveal | attempt ID required (or explicit skip/answer_seen) |
| POST /api/reviews/{id}/rate | actual grade, attempt ID, request ID, expected card version |
| GET /api/search?q= | grouped matches, snippets, link IDs, pagination |
| POST /api/intake | single input, source type, optional concept/session, preview then commit |
| POST /api/bridge/start | generate copyable session packet |
| POST /api/bridge/import | validated intake for bridge_id, payload, idempotency |
| GET/POST/PATCH /api/notes | notes and revision/correction |
| GET/POST /api/artifacts | selected code/output/source/project metadata; no arbitrary path |
| GET /api/progress | factual counts and linked evidence |
| GET /api/til/{date} | current draft, revision, scope, status |
| POST /api/til/{date}/prepare | idempotent generation by input hash |
| PATCH /api/til/{date} | manual edit/exclusions, expected revision |
| POST /api/til/{date}/publish | private approved scope or manual export, exact revision |
| POST /api/til/{date}/retry | retry safe git operation, reconcile remote first |
| GET/PATCH /api/settings | non-secret settings only |
| GET/POST /api/auth/chatgpt/... | start/status/disconnect and loopback callback per official flow |
| GET /api/models | actually available model IDs |
| GET /api/export | explicit JSON/Markdown/SQLite snapshot |
| DELETE /api/{resource}/{id} | explicit user deletion with derived invalidation |

Use 400/422 invalid, 409 stale/conflict, 401/403 auth, 429 quota, 503 provider unavailable; error payload `{code,message,retryable,request_id}`. Local API validation failures do not mean external service failure. Each feature must define transaction boundary and unique keys before implementation.

## Security
Loopback binding, Host and Origin allowlist, CSRF protection, local session nonce, no wildcard CORS. Treat markdown/code as untrusted and sanitize HTML. No arbitrary shell execution or external URLs from model; git subprocess argument array and directory allowlist. Credential manager/owner-only secret store, never SQLite/export/log. Explicit selected files only, size cap, path traversal/symlink checks, no secret files. Public automatic posting not MVP. User can correct/delete records and export; external copies not silently deleted. Do not assert data privacy beyond implemented and tested controls.
