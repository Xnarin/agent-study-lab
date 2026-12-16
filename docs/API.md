# HTTP API

> v4.1 · 2026-12-16 · Normative · Owns: endpoints, request/response rules, error format, idempotency and versioning per endpoint.
> Tables are defined in `DATA_MODEL.md`; enum values in `STATES_AND_ENUMS.md`. `scripts/check_spec.py` checks that every table named in the Tables column exists and is introduced no later than the endpoint's phase.

## 1. Conventions
- **R-API-01** · MUST · A0 · F09 — JSON over HTTP on the loopback server; paths start with `/api`. The UI is served from the same origin.
- **R-API-02** · MUST · A0 · F09 — Errors use `{"code", "message", "retryable", "request_id"}` with status 400/422 invalid input, 404 not found, 409 conflict (`stale_version`, `invalid_transition`, `in_progress`, `idempotency_mismatch`), 401/403 auth, 429 quota (Native only), 503 provider unavailable. Local validation errors are never reported as provider errors.
- **R-API-03** · MUST · A0 · F09 — Endpoints with an Idempotency scope require `request_id` and follow `request_log` rules (`STATES_AND_ENUMS.md` §8). Other mutating endpoints SHOULD accept `request_id`.
- **R-API-04** · MUST · A0 · F09 — Requests that change a session or card include `expected_row_version`; mismatch returns 409 `stale_version` with the current state.
- **R-API-05** · MUST · A0 · F09 — List endpoints use cursor pagination (`cursor`, `limit` ≤ 100) ordered by time, newest first unless stated.
- **R-API-06** · MUST · A0 · F24 — Responses never include secrets; review endpoints never include the expected answer before the answer/skip step.
- **R-API-07** · MUST · A0 · F24 — Mock rows are excluded unless `include_mock=true` is passed (developer views only).

## 2. Endpoints
| Method | Path | Phase | Tables | Idempotency | Purpose |
|---|---|---|---|---|---|
| GET | /api/health | A0 | settings | — | launcher/readiness check; schema version |
| GET | /api/today | A0 | study_sessions, review_cards, concepts, session_concepts | — | resume, due list, one recommendation with reason, recent sessions (B: TIL state) |
| GET | /api/providers | A0 | settings | — | each provider kind: available, verified, reason |
| GET | /api/concepts | A0 | tracks, concepts | — | curriculum list (`track`, `q`, `include=evidence` from A1) |
| GET | /api/concepts/{concept_id} | A0 | concepts, concept_objectives, misconceptions, concept_sources, sources, concept_note_revisions, session_concepts | — | concept page data |
| POST | /api/sessions | A0 | study_sessions, session_concepts, request_log | session_create | body: mode, concept_id?, parent_session_id?, time_budget_minutes? → session; pauses the active one |
| GET | /api/sessions | A0 | study_sessions, session_concepts | — | History list by local date; A1 filters: mode, concept_id, from, to |
| GET | /api/sessions/{session_id} | A0 | study_sessions, session_messages, turn_requests, session_summaries | — | transcript in order, pending question, open turn, summary |
| POST | /api/sessions/{session_id}/turns | A0 | session_messages, turn_requests, attempts, evaluations, review_cards, request_log | turn | body: body, expected_row_version, answer_to_question_id? → saved user message (+attempt) and turn (null for Offline) |
| GET | /api/sessions/{session_id}/turns/{request_id} | A0 | turn_requests, session_messages | — | turn status/result for reconnect |
| GET | /api/sessions/{session_id}/turns/{request_id}/stream | A0 | turn_requests | — | SSE: `delta`, `done`, `error`; resumable by re-fetching status |
| POST | /api/sessions/{session_id}/turns/{request_id}/retry | A0 | turn_requests, request_log | turn | new turn row (`attempt_no + 1`) for the same user message; body: new request_id |
| POST | /api/sessions/{session_id}/actions | A0 | study_sessions, session_messages, questions, request_log | action | `pause`, `resume`, `hint`, `reveal`, `change_mode`, `present_question` (next fixed/template; A1 generated), `disclose_help` |
| POST | /api/sessions/{session_id}/finish | A0 | study_sessions, session_summaries, concept_note_revisions, review_cards, derived_evidence, request_log | finish | idempotent; returns summary, note revisions, created cards |
| PUT | /api/sessions/{session_id}/concepts/{concept_id} | A1 | session_concepts | — | user links a concept |
| DELETE | /api/sessions/{session_id}/concepts/{concept_id} | A1 | session_concepts | — | user removes a link |
| DELETE | /api/sessions/{session_id} | A1 | study_sessions, derived_evidence | — | delete with invalidation (R-DATA-13); `confirm=true` required |
| GET | /api/attempts/{attempt_id} | A0 | attempts, evaluations, evaluation_objectives | — | attempt with all evaluation rows |
| POST | /api/attempts/{attempt_id}/self-assessment | A0 | evaluations, evaluation_objectives, request_log | self_assessment | objective verdicts from the checklist |
| POST | /api/attempts/{attempt_id}/decline | A0 | attempts | — | `evaluation_state = declined` |
| POST | /api/attempts/{attempt_id}/evaluate | A1 | attempts, evaluations, evaluation_objectives, ai_calls, request_log | evaluation_run | user-triggered Native evaluation of one pending/failed attempt |
| POST | /api/evaluations/run-pending | A1 | attempts, evaluations, ai_calls, request_log | evaluation_run | user-triggered batch over selected pending attempts; reports per-attempt result |
| POST | /api/attempts/{attempt_id}/corrections | A1 | evaluations, evaluation_objectives, derived_evidence, request_log | correction | manual verdict(s) + reason; appends `correction` row |
| DELETE | /api/attempts/{attempt_id} | A1 | attempts, review_events, derived_evidence | — | delete with invalidation |
| GET | /api/reviews/due | A0 | review_cards, questions | — | due cards (question only) |
| POST | /api/reviews/{card_id}/answer | A0 | attempts, evaluations, request_log | review_answer | answer text or `skip` → attempt; response reveals expected answer + rubric checklist |
| POST | /api/reviews/{card_id}/rate | A0 | review_cards, review_events, request_log | review_rate | rating, attempt_id, expected_row_version |
| POST | /api/reviews/{card_id}/suspend | A1 | review_cards | — | suspend with reason |
| POST | /api/reviews/{card_id}/unsuspend | A1 | review_cards | — | 409 if another active card has the key |
| POST | /api/questions | B | questions, question_objectives | — | user question (`question_origin = user`) from a failure analysis (R-CODE-02) |
| POST | /api/questions/{question_id}/card | A1 | review_cards, questions | — | `복습 카드로 추가` for a generated question |
| GET | /api/notes/concepts/{concept_id} | A0 | concept_note_revisions, derived_evidence | — | current revision, all revisions, stale flag |
| PATCH | /api/notes/concepts/{concept_id} | A1 | concept_note_revisions, request_log | note_edit | markdown + base_revision → new `user` revision |
| POST | /api/notes/concepts/{concept_id}/revisions/{revision}/accept | A1 | concept_note_revisions | — | accept proposal |
| POST | /api/notes/concepts/{concept_id}/revisions/{revision}/reject | A1 | concept_note_revisions | — | reject proposal |
| PATCH | /api/concepts/{concept_id} | A1 | concepts | — | priority_override, user aliases, archived |
| POST | /api/concepts | A1 | concepts, concept_objectives, questions | — | user concept (+ template objective/question) |
| POST | /api/concepts/{concept_id}/objectives | A1 | concept_objectives | — | accept a model-proposed or user objective |
| GET | /api/search | A1 | concepts, session_messages, session_summaries, concept_note_revisions, sources | — | `q`, `types`, cursor; grouped results (B adds practice_records, artifacts, til_revisions) |
| GET | /api/progress | A1 | attempts, evaluations, evaluation_objectives, review_events, concept_objectives | — | counts with denominators per concept/track |
| POST | /api/bridge/packets | A1 | bridge_packets, questions, request_log | bridge_packet | session_id → packet text |
| GET | /api/bridge/packets/{packet_id} | A1 | bridge_packets | — | packet text again |
| POST | /api/intake/preview | A1 | intake_items | — | kind, payload, bridge_packet_id? → draft with parsed preview or error |
| GET | /api/intake | A1 | intake_items | — | drafts and recent commits |
| POST | /api/intake/{intake_id}/commit | A1 | intake_items, session_messages, attempts, evaluations, sources, session_sources, request_log | intake_commit | preview edits (roles, assistance, links), `finish_session` flag |
| POST | /api/intake/{intake_id}/discard | A1 | intake_items | — | discard draft |
| GET | /api/sources/{source_id} | A0 | sources, concept_sources | — | source detail |
| POST | /api/sources | A1 | sources | — | user source |
| PATCH | /api/sources/{source_id} | A1 | sources, derived_evidence | — | correction; invalidates dependents |
| DELETE | /api/sources/{source_id} | A1 | sources, derived_evidence | — | delete with invalidation |
| GET | /api/settings | A0 | settings | — | non-secret settings |
| PATCH | /api/settings | A0 | settings | — | partial update; unknown keys rejected |
| GET | /api/models | A1 | ai_calls | — | model IDs actually returned by Native (never a hardcoded list) |
| GET | /api/auth/native/status | A1 | settings | — | connected, verified, scopes (flow per U-NAT-01) |
| POST | /api/auth/native/start | A1 | settings | — | begin official sign-in flow |
| GET | /api/auth/native/callback | A1 | settings | — | loopback callback |
| POST | /api/auth/native/disconnect | A1 | settings | — | remove stored credentials |
| GET | /api/practice | B | practice_records, practice_concepts | — | Labs and coding list (`kind`) |
| POST | /api/practice | B | practice_records, practice_concepts | — | create lab/coding record |
| PATCH | /api/practice/{practice_id} | B | practice_records, derived_evidence | — | update fields |
| DELETE | /api/practice/{practice_id} | B | practice_records, derived_evidence | — | delete with invalidation |
| POST | /api/artifacts | B | artifacts | — | text or one user-selected file (multipart), size cap |
| GET | /api/artifacts/{artifact_id} | B | artifacts | — | artifact content |
| GET | /api/projects | B | projects | — | projects list |
| POST | /api/projects | B | projects | — | create project |
| PATCH | /api/projects/{project_id} | B | projects | — | update/archive |
| GET | /api/til | B | til_revisions, publications | — | calendar/list by date range |
| GET | /api/til/{local_date} | B | til_revisions, publications, derived_evidence | — | current and all revisions, stale flag, publication states |
| POST | /api/til/{local_date}/prepare | B | til_revisions, derived_evidence, ai_calls, request_log | til_prepare | generate or reuse by input_hash |
| PATCH | /api/til/{local_date} | B | til_revisions, request_log | til_edit | edit/exclusions + base_revision → new `user` revision |
| POST | /api/til/{local_date}/revisions/{revision}/accept | B | til_revisions | — | accept proposal |
| POST | /api/til/{local_date}/revisions/{revision}/reject | B | til_revisions | — | reject proposal |
| POST | /api/til/{local_date}/publish | B | publications, til_revisions, request_log | til_publish | revision, channel (`local_file`/`git`) |
| POST | /api/til/{local_date}/reconcile | B | publications | — | resolve `unknown` push state |
| GET | /api/til/{local_date}/velog | B | til_revisions | — | title, tags, body for copy/download |
| POST | /api/day/close | B | daily_closes, til_revisions, request_log | day_close | manual close of a local date |
| POST | /api/settings/git/verify | B | settings | — | check working copy, branch, remote, visibility; returns findings |
| GET | /api/progress/weekly | C | attempts, evaluations, review_events, practice_records | — | weekly review |
| POST | /api/export | C | settings | — | JSON + Markdown export with scope |
| POST | /api/backup | C | settings | — | SQLite backup API snapshot |
| POST | /api/backup/verify | C | settings | — | restore snapshot into a temporary DB and check |

## 3. Turn request flow
1. `POST /turns` validates `expected_row_version`, stores the user message (and attempt if `answer_to_question_id`), then creates the turn row (`pending`) if the provider supports `turn` — one transaction. Response 202 with `request_id`.
2. The provider call runs outside the transaction. Output streams to `/stream` subscribers. On the final event the assistant message is committed and the turn becomes `completed`.
3. A duplicate `POST` with the same `request_id` returns the stored turn; the client reconnects with `GET /turns/{request_id}`.
4. On server start, turns still `pending`/`streaming` become `interrupted`; partial text (if any) is kept as an `incomplete` message.
