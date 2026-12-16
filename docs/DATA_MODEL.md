# Data model — normalized evidence, lightweight projections

Use integer or UUID stable IDs, UTC timestamps, explicit foreign keys and version columns on mutable records. All core tables have created_at and updated_at where meaningful. No duplicated transcript in event warehouse, no persisted mutable `mastery_level` or `retention_status`. Compute views from effective attempts and review events. Settings in local YAML (non-secret), credentials in OS secret store. Migration order follows feature phases.

## Core tables (Phase A)
| Table | Required fields / constraints |
|---|---|
| concepts | id, track_key, title, aliases_json, priority, objectives_json (stable IDs), estimated_minutes, seed_version, archived; unique stable ID |
| concept_edges | source_id, target_id, kind (`prerequisite/related`); unique triple; prerequisite DAG only |
| study_sessions | id, mode, primary_concept_id nullable, status, started_at, ended_at, version, parent_session_id nullable, bridge_id nullable; close evidence hash |
| session_messages | id, session_id, ordinal, role (`user/assistant/unknown`), body, origin (`native/bridge/import/mock`), request_id, turn_status, assistance_event, created_at; unique(session,ordinal), unique(session,request_id,role) for turn messages |
| questions | id, concept_id, objective_ids_json, prompt, rubric_json, rubric_version, task_type, source_refs_json, fixed_card_key nullable, created_at; immutable once used |
| attempts | id, question_id, session_id nullable, message_id nullable, answer, origin, assistance, assistance_reason, timing, transfer flag, evaluated_at, ai_verdict, effective_verdict, objective_results_json, evidence_quote/offsets, evaluator_model/prompt_version, needs_review, correction_history_json, request_id unique; preserve original assessment |
| review_cards | id, concept_id, question_id, objective_key, version, canonical_answer, fsrs_state_json, fsrs_version, due_at, active, version_counter; one active card per objective+fixed question key |
| review_events | id, card_id, attempt_id, actual_rating, reviewed_at, prior_state_json, next_state_json, request_id unique; unique(card_id,attempt_id) |
| study_notes | id, concept_id nullable, session_id nullable, revision, markdown, evidence_refs_json, source_refs_json, unresolved_json, status, input_hash; unique(session,revision) where session exists; user edit/derived flag |

Core is nine tables (including edge table); the exact count is not a metric. Use simple JSON for bounded objective results and correction history, with typed validation. If concurrent edit history needs stronger queries later, split into append-only table; no speculative event store now. Multiple concept references on a session are derived from question/attempt and note associations or explicit link table when necessary; don't duplicate sessions.

## Phase B/C tables
| Table | Required fields / constraints |
|---|---|
| sources | id, title, url, excerpt, provenance (`link_only/user_excerpt/verified_excerpt/unverified_model`), retrieved_at nullable, concept_id/session_id nullable, content_hash, correction status |
| artifacts | id, session_id, concept_id nullable, project_id nullable, kind (code/output/prediction/experiment/solution), path or text, content_hash, provenance, verification (`self_report/user_output/app_verified/ai_example/unknown`), include_in_export false by default, hypothesis/actual/conclusion optional |
| projects | id, name, local_repo_ref or approved link, description, user_role nullable, archived, selected artifact IDs; not proof of authorship |
| daily_tils | id, local_date KST, revision, title, tags_json, markdown, evidence_manifest_json, input_hash, content_hash, status, user_edited, exclusions_json, created_at; unique(local_date,revision); one current version via max accepted revision or explicit current flag unique per date |
| publication_state | local_date, revision, channel, target path, approved scope/hash, local commit SHA nullable, confirmed remote SHA nullable, status, last_error, updated_at; unique(date,revision,channel); compact persistent status, not generalized outbox |

Model turn state can live on messages or small `turn_requests` table if needed for reliable streaming (one request per user action). Mock session flag excludes from real views and TIL. Source and artifact linking may use join tables where multiple references matter; avoid duplicate content blobs.

## Derived data / invariants
- History: ordered raw session messages with original speaker and source. Completed sessions not rewritten to resume; fork or separate linked session. Summary references original IDs. Deleting a raw record explicitly invalidates related assessment, card, note and TIL claims; derived index rebuilt. Remote copies need separate user action.
- Concept page: select latest accepted note revisions, linked raw evidence, relevant source and cards. Do not merge concepts automatically if ambiguous; aliases preserve original IDs or migration references.
- Progress: compute independently demonstrated objective coverage and latest independent failures, assisted evidence separately. Retention from actual delayed attempts and scheduled reviews; FSRS prediction not proof. Distinguish no data and wrong data.
- Assessment correction: effective verdict change is atomic with appended old/new verdict/reason/time; stale projections refreshed. If changed question/answer invalidates card, suspend version rather than retroactively altering schedule. If prior user rating was mistaken, explicit reschedule/reset action, not automatic silent history rewrite.
- TIL: gather eligible non-mock records by actual KST activity time; cross-midnight messages use own dates. `input_hash` over sorted evidence IDs+versions+exclusions; identical inputs reuse current version. If user-edited and new evidence arrives, generate proposed new revision/diff, don't overwrite. Archive snapshots in DB; file at date path is accepted current revision only. No public raw chat or assessment data.
- Backup/export: snapshot DB + JSON schema version + Markdown; no auth tokens or credential settings. Verify restore on temporary database, never overwrite live data without explicit user confirmation.
