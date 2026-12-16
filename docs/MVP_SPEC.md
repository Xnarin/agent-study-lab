# MVP implementation contract

## Product
One local workspace replacing separate learning management, note-taking, review and TIL tools for a CS graduate preparing for non-finance AI Agent/Applied AI/AI Backend roles. Desktop first. Korean interface. No extra paid LLM API by default. Full product retained; MVP is a vertical slice, not a permanent feature deletion.

## Phase 1A: first usable release
- Today: due reviews, resume, one recommended new concept, free study. Default one new concept per day, optional additional topics.
- Study: Learn/Recall/Deep Dive/Practice/Interview/Free Study use a common conversation component; initial interview and practice can be lightweight text workflows. Direct questions and skip allowed. Save each turn and resume.
- Provider: Bridge and Offline usable before real OAuth; Mock separate. Official ChatGPT Plan provider enabled only after real consent and complete response. Bridge imports once per session, with a per-turn option when genuinely needed.
- Assessment: versioned question/rubric, learner answer, assistance (`none/hint/answer_seen`; visible sources count as assisted), task type (recall/explanation/application/engineering), timing (immediate/delayed), correct/partial/incorrect/unassessed, evidence and corrections. Keep suggested and effective verdict separate; derive displayed mastery.
- Review: fixed question cards, actual Again/Hard/Good/Easy selected by user, FSRS state and review history; answer hidden before response. No schedule updates from transfer questions alone.
- Knowledge/History/Search: simple concept list with linked notes, original sessions with resume, search across concept titles, messages, notes; TIL/Labs results join as those records exist. Progress: factual counts and weaknesses, no invented scores. Roadmap uses same concept list.
- Intake: one input for external notes, ChatGPT exports, links, code/output; provenance retained; no mastery increase from AI summary or URL alone.
- Seeds: all track headings and concept outline; three detailed offline concepts (process/thread, concurrency/async, ML training/inference), each with goal, rubric, fixed question, source, example and misconception.
- Session close: automatic local note and review candidates; editable, searchable, exportable. Incomplete summary stays pending; recording is never blocked.

## Phase 1B: complete daily workflow (core MVP, not optional)
- KST daily aggregation from real session/attempt/artifact records; one date, one current local Markdown, history via revision snapshots/Git. No empty posts.
- Default local only; opt-in Git CLI push to a dedicated private repo with existing credentials; generated paths only. Public publishing is manual after preview. Velog title/tags/body copy provided.
- Labs, TIL library and search links, text project deep dive and coding-test intake available. No IDE or problem platform clone.

## Minimal storage and endpoints
SQLite + SQLAlchemy migrations. Canonical tables: `concepts`, `concept_edges`, `study_sessions`, `session_messages`, `questions`, `attempts`, `review_cards`, `review_events`, `study_notes`; add `artifacts`, `sources`, `daily_tils` and project linkage as needed for the corresponding feature. No separate event warehouse or mastery table. See DATA_MODEL for constraints. Endpoints: today, concepts, sessions/messages/finish, assessments, reviews, search, intake, export, progress, til, integrations; see ARCHITECTURE. Settings in local YAML (non-secret) and OS credential storage; minimal settings controls.

## Acceptance (first slice)
1. Start within two clicks, study a concept, enter an answer, refresh, restore, end without a form, reopen original conversation and note, answer a review card.
2. Correct assisted answer does not become independent mastery; AI suggestion is editable and traceable. Duplicate request does not create duplicate cards or advance the schedule twice.
3. Model outage leaves answer saved; Bridge/Offline still work; no paid fallback. Mock data never appears as real progress.
4. Two same-day sessions produce a single local TIL with real evidence; new work updates without overwriting manual edits. Git failure never loses local record. No public posting without user action.
5. Search retrieves Korean short keywords, English terms and user messages; results navigate to source. Delete/correct updates search and derived views.

## Out of initial scope
Automatic Velog posting, public automatic publishing, graph visualization, semantic retrieval, sandbox execution, voice, mobile remote access, multi-user, Redis/Celery/Kubernetes, multi-agent and paid API. Project deep dive, interview and coding-test flows deepen after the core slice; the final feature set remains in FEATURES.
