# Requirements and phase scope

> v4.1 · 2026-12-16 · Normative · Owns: feature IDs (F), product-level requirements (R-GEN … R-APT), phase definitions and what each phase guarantees.
> Replaces the v4 MVP spec and feature inventory. Detailed rules live in the owner documents listed in `INDEX.md`; this file states *what* must hold, the owner document states *how*.

## 1. Requirement format
`- **R-<AREA>-NN** · <MUST|SHOULD|MAY> · <phase> · <features> — statement`

- MUST: required for the phase to exit. SHOULD: expected; a deviation needs a recorded reason in the phase report. MAY: optional; build only when the phase plan says so or the user asks.
- The phase is the first phase in which the requirement is guaranteed; it stays guaranteed afterwards.
- Every requirement ID is defined exactly once across `docs/`. Tests reference IDs in `ACCEPTANCE_TESTS.md`.

## 2. Phases
Phases order dependencies. They are not deadlines and never delete product scope. No development time cap applies.

| Phase | Purpose | Exit |
|---|---|---|
| **A0** | Verify the core learning loop first: Today → Study (Offline/Mock) → saved answer → self/pending evaluation → summary and concept note → review card → History. A0 is an implementation step, not a reduced final MVP. | A0 tests in `ACCEPTANCE_TESTS.md` §3 pass |
| **A1** | First complete learning workspace: Bridge, Native (when verified), all six modes, model evaluation, corrections, Knowledge, Roadmap, Progress, Search, Intake, deletion. | A1 tests pass |
| **B** | Complete daily workflow: practice records, Labs, coding test, project deep dive, daily TIL, Git publishing, Velog draft, daily close. | B tests pass |
| **C** | Deeper use and optional extensions: curriculum expansion, timed/mixed interview, weekly review, backup/restore, richer source inspection, verified Velog posting and other MAY extensions. | C tests pass for implemented items |

Native ChatGPT plan verification is an **independent track** (`INTEGRATIONS.md` §1). No phase exit depends on it.

## 3. Feature inventory and per-phase guarantees
"—" means nothing new in that phase. Every feature keeps its v4 scope; only the order changed.

| ID | Feature | A0 | A1 | B | C |
|---|---|---|---|---|---|
| F01 | Roadmap / curriculum | full curriculum loaded from seeds; concept picker | Roadmap screen; priority/alias edits; user concepts | — | new detailed seeds (user-approved) |
| F02 | Today | resume, due reviews, one recommendation with reason, free start, time budget | — | TIL status and `오늘 마치기` | — |
| F03 | Diagnostic | — | optional check question for familiar concepts | — | — |
| F04 | Study modes / tutor | `learn`, `recall`, `free` with Offline and Mock | `deep_dive`, `practice`, `interview`; Native and Bridge behavior | project-linked deep dive | — |
| F05 | Practice | — | practice questions with text submission | linked to practice records | structured experiment templates (MAY) |
| F06 | Assessment | questions/rubrics, attempts, assistance, self-assessment, pending evaluation | Native evaluation, Bridge candidates, corrections | — | — |
| F07 | Notes | template session summary and cumulative concept note | model generator, user edit, proposals, stale marking | — | — |
| F08 | Review (FSRS) | fixed-question cards, hidden answer, explicit rating | suspend/unsuspend | — | — |
| F09 | Resume / reliability | refresh/restart restore, idempotent requests, turn recovery | — | — | — |
| F10 | Knowledge + Progress | minimal concept page | full concept page; Progress with denominators | labs/TIL links | filters, alias merge |
| F11 | Interview | — | text interview, feedback at end | — | timed, mixed and project sets |
| F12 | Resource intake | seed sources displayed | single Intake (text, link, Bridge result) | user-selected file intake | richer inspection |
| F13 | Labs | — | — | practice records + Labs view | structured experiments (MAY) |
| F14 | Weekly review | — | — | — | weekly report |
| F15 | Settings | minimal: timezone, time budget, provider | provider and Native connection | Git, close time, log folder | full preferences |
| F16 | Data management | migrations, ID policy | deletion and correction propagation | — | export, backup, restore check |
| F17 | Optional extensions | — | — | — | MAY items (R-EXT-01) |
| F18 | History | list, open, resume, fork | filters, search integration | — | — |
| F19 | Daily TIL | — | — | per-date revisions, library | — |
| F20 | Git publishing | — | — | dedicated repo, local_only/private_auto | — |
| F21 | Artifact intake | — | — | text and selected-file artifacts | editor integration (MAY) |
| F22 | Velog | — | — | draft + copy/export | automatic posting after verification (MAY) |
| F23 | Daily close | — | — | manual, scheduled, catch-up | — |
| F24 | Providers | Offline, Mock | Bridge; Native once verified | — | Bridge per-turn (MAY) |
| F25 | Bridge / external dialogue intake | — | packet export + result import | — | — |
| F26 | Delayed recall / transfer | timing and transfer recorded; FSRS separation | counts in Progress | — | — |
| F27 | Coding test | — | — | coding records linked to concepts | failure-pattern review |
| F28 | Project deep dive | — | — | project registry + deep dive sessions | cross-project / system design |
| F29 | Unified search | — | concepts, messages, summaries, notes, sources | practice, artifacts, TIL | FTS5/semantic (MAY) |
| F30 | Source provenance / correction | provenance on seed sources | correction + stale marking | — | verified-excerpt workflow |
| F31 | Aptitude checklist | — | — | — | optional checklist (MAY) |

## 4. Requirements

### General
- **R-GEN-01** · MUST · A0 · F16 — One local workspace and one canonical record; every view (Knowledge, History, Search, Progress, Roadmap, Labs, TIL) is a view of the same records, not a separate input.
- **R-GEN-02** · MUST · A0 · F02 — No duplicate input: the user is never asked to re-enter a topic, title, tag, answer or result the app already has. No daily form.
- **R-GEN-03** · MUST · A0 · F02 — Korean UI, desktop first, keyboard navigable with visible focus, accessible names on controls.
- **R-GEN-04** · MUST · A0 · F24 — The app never calls a paid API, never switches to paid inference, and never initiates a purchase or extra-credit use.
- **R-GEN-05** · MUST · A0 · F24 — Unconnected or unverified integrations are labeled as such; no placeholder or fixture is presented as working functionality or real progress.
- **R-GEN-06** · MUST · A0 · F24 — Mock data is visibly marked and excluded per R-DATA-06.
- **R-GEN-07** · MUST · A0 · F24 — A missing or failing external integration never blocks local study, recording or review.
- **R-GEN-08** · MUST · A0 · F06 — AI-written text is never stored, shown or counted as the learner's answer or achievement.

### Today (F02)
- **R-TODAY-01** · MUST · A0 · F02 — Today shows: resume (only if an active/paused session exists), due review count with estimated minutes, exactly one recommended new concept with reason/objective/estimated time, free-question start, recent sessions.
- **R-TODAY-02** · MUST · A0 · F02 — A study session starts within two clicks from app open.
- **R-TODAY-03** · MUST · A0 · F02 — Recommendation is deterministic and makes no model call (`LEARNING_DESIGN.md` §2).
- **R-TODAY-04** · MUST · A0 · F02 — The user can override the recommendation, pick any concept, or study additional topics; one new concept is only the default.
- **R-TODAY-05** · MUST · A0 · F02 — Time budget choice (25/50/90 minutes, default 25) caps the due review list.
- **R-TODAY-06** · MUST · B · F23 — Today shows the TIL state for the local date and an `오늘 마치기` action.

### Study (F03, F04, F09, F18)
- **R-STUDY-01** · MUST · A0 · F04 — All modes share one conversation screen; A0 provides `learn`, `recall`, `free`.
- **R-STUDY-02** · MUST · A1 · F04 — `deep_dive`, `practice` and `interview` modes are available.
- **R-STUDY-03** · MUST · A0 · F04 — The user can ask directly, say `모르겠다`, skip a question or change mode at any time; no forced quiz, form or step sequence.
- **R-STUDY-04** · MUST · A0 · F09 — The learner's message is committed before any provider call.
- **R-STUDY-05** · MUST · A0 · F09 — After refresh or restart, the transcript, pending question and turn status are restored.
- **R-STUDY-06** · MUST · A0 · F09 — At most one in-flight turn per session; duplicate requests return the stored result.
- **R-STUDY-07** · MUST · A0 · F18 — Completed sessions are read-only for messages and attempts (concept links and derived-document revisions stay editable; a Bridge import for a completed session goes into a new continuation session); `이어서 새 세션` creates a new session with `parent_session_id`.
- **R-STUDY-08** · MUST · A0 · F07 — Finishing needs one action and no form; it returns to Today and creates the summary, note revision and cards automatically.
- **R-STUDY-09** · MUST · A0 · F04 — Sessions are linked to concepts through `session_concepts` (`primary`, `question` in A0).
- **R-STUDY-10** · MUST · A1 · F04 — The user can add/remove session concept links; Native summaries may add `model_suggested` links.
- **R-STUDY-11** · MUST · A0 · F06 — An answer is an explicit submission to a presented question (`답변으로 제출`, default on while a question is pending). Free messages are never graded retrospectively.
- **R-STUDY-12** · MUST · A0 · F06 — Hint and reveal on the pending question are recorded and determine the attempt's assistance.
- **R-STUDY-13** · MUST · A1 · F03 — For a concept with prior evidence or a user claim of familiarity, Study offers an optional check question first; for a new concept it starts with explanation. Neither is forced.
- **R-STUDY-14** · SHOULD · A0 · F09 — Pause/resume is available; starting or resuming another session pauses the active one.

### Providers (F24, F25)
- **R-PROV-01** · MUST · A0 · F24 — Provider behavior follows the matrix in `AI_TUTOR.md` §2. A0 ships Offline and Mock.
- **R-PROV-02** · MUST · A0 · F24 — Offline never produces an AI reply, question, evaluation or summary; it shows seed/template content and saves everything for later.
- **R-PROV-03** · MUST · A1 · F24 — Native is enabled only after the verification checklist (`INTEGRATIONS.md` §1.3) passes on the user's own account; until then it is shown as unverified and cannot be selected.
- **R-PROV-04** · MUST · A0 · F24 — Native verification runs independently of implementation phases and never blocks them.
- **R-PROV-05** · MUST · A1 · F25 — Bridge default is one session-level prompt export and one result import (`AI_TUTOR.md` §7).
- **R-PROV-06** · MAY · C · F25 — Bridge per-turn export/import.
- **R-PROV-07** · MUST · A0 · F24 — Provider state and errors are shown as observed; remaining quota is never invented.
- **R-PROV-08** · MUST · A1 · F24 — On a Native failure the learner input is kept, the error shown, and retry, Bridge or Offline offered; never a paid fallback.

### Assessment (F06, F26)
- **R-EVAL-01** · MUST · A0 · F06 — A question and its rubric are stored (versioned, immutable once presented) before the question is shown.
- **R-EVAL-02** · MUST · A0 · F06 — An attempt keeps the verbatim answer, assistance (+reason), timing, origin and the question version (task type, transfer).
- **R-EVAL-03** · MUST · A0 · F06 — Evaluation runs only for attempts, and attempts exist only at the trigger points in `AI_TUTOR.md` §5.1. Ordinary chat turns are never evaluated.
- **R-EVAL-04** · MUST · A0 · F06 — Evaluations are append-only; the effective verdict is the latest row; earlier rows remain visible.
- **R-EVAL-05** · MUST · A0 · F06 — An attempt with assistance other than `none` never counts as independent evidence.
- **R-EVAL-06** · MUST · A0 · F06 — Without a model, attempts stay `pending`; the user may self-assess with the rubric checklist (`evaluator_kind = self`), labeled in every view.
- **R-EVAL-07** · MUST · A1 · F06 — Pending evaluations run only on explicit user action (single or batch) while Native is available.
- **R-EVAL-08** · MUST · A0 · F26 — Transfer/application attempts never update FSRS and are shown separately from fixed review results.
- **R-EVAL-09** · MUST · A0 · F06 — Mastery levels and retention are derived at read time (`LEARNING_DESIGN.md` §4).
- **R-EVAL-10** · MUST · A1 · F06 — The user can correct a verdict with a reason; derived views refresh and affected derived documents become stale.
- **R-EVAL-11** · MUST · A1 · F25 — Imported attempts default to assistance `unknown`; the user may confirm `none` in the import preview; the import origin is always shown.

### Review (F08)
- **R-REV-01** · MUST · A0 · F08 — A review card is one fixed question key; at most one active card per key; a question covering several objectives yields one card.
- **R-REV-02** · MUST · A0 · F08 — Cards are created only by the rules in `LEARNING_DESIGN.md` §5.
- **R-REV-03** · MUST · A0 · F08 — The expected answer is hidden until the user answers or skips; skip records assistance `answer_seen`.
- **R-REV-04** · MUST · A0 · F08 — FSRS state changes only from an explicit user rating; model feedback never rates.
- **R-REV-05** · MUST · A0 · F08 — Rating is idempotent per request and rejected with 409 on a stale `row_version`.
- **R-REV-06** · MUST · A0 · F08 — A new content version of a question suspends the old card and starts a new card; history is not transferred.
- **R-REV-07** · MUST · A0 · F08 — Review works fully with the Offline provider.
- **R-REV-08** · MUST · A0 · F08 — If scheduling fails, the transaction rolls back, the saved answer and previous due state remain, and no other algorithm is substituted.
- **R-REV-09** · MUST · A0 · F08 — Review is its own screen (answer → reveal → rating), reusing shared components, not a chat mode.
- **R-REV-10** · MUST · A1 · F08 — The user can suspend and unsuspend cards.

### Notes (F07)
- **R-NOTE-01** · MUST · A0 · F07 — Raw session messages are preserved; each finished session gets a session summary revision.
- **R-NOTE-02** · MUST · A0 · F07 — Each concept has one cumulative concept note, revised across sessions.
- **R-NOTE-03** · MUST · A0 · F07 — The template generator produces summaries and note revisions without a model.
- **R-NOTE-04** · MUST · A1 · F07 — With Native, summaries and note proposals use the model and fall back to the template on failure.
- **R-NOTE-05** · MUST · A0 · F07 — A generated note revision is auto-accepted when the current revision is not user-edited.
- **R-NOTE-06** · MUST · A1 · F07 — The user can edit a note (new `user` revision); later generated updates to a user-edited note become `proposed` revisions with a diff.
- **R-NOTE-07** · MUST · A0 · F07 — Derived documents link their evidence, separate learner statements from AI explanation, and never state mastery that the evidence does not support.

### Knowledge, History, Search (F10, F18, F29)
- **R-KNOW-01** · MUST · A0 · F10 — A minimal concept page shows objectives, current note, sources, misconceptions and linked sessions.
- **R-KNOW-02** · MUST · A1 · F10 — The full concept page adds objective evidence status (assisted/independent/latest failure), attempts, cards, prerequisites/related and note revisions.
- **R-KNOW-03** · MUST · B · F10 — Concept pages link practice records, artifacts and TIL dates.
- **R-KNOW-04** · SHOULD · C · F10 — Filters, alias merge and canonical concept choice.
- **R-HIST-01** · MUST · A0 · F18 — History lists sessions by local date (newest first) and opens the transcript in original order with origin, assistance and evaluation labels.
- **R-HIST-02** · MUST · A0 · F18 — From History the user resumes active/paused sessions and forks completed ones.
- **R-HIST-03** · MUST · A1 · F18 — History filters by mode, concept and date range.
- **R-SRCH-01** · MUST · A1 · F29 — One search covers concept titles/aliases, messages, summaries, notes and sources; B adds practice records, artifacts and TIL.
- **R-SRCH-02** · MUST · A1 · F29 — Korean 1–2 character terms and English terms match (NFC, case-insensitive English, escaped literal substring).
- **R-SRCH-03** · MUST · A1 · F29 — Results are grouped by type with snippet, date and highlight, and open the original by stable ID; an empty query shows recent items.
- **R-SRCH-04** · MUST · A1 · F29 — Edits and deletions are reflected in the next search.
- **R-SRCH-05** · MAY · C · F29 — FTS5 index or semantic retrieval.

### Intake and sources (F12, F25, F30)
- **R-INTK-01** · MUST · A1 · F12 — One Intake panel accepts Bridge results, chat text, notes and links; code/output text and project documents are accepted from B, when `artifacts` and `projects` exist.
- **R-INTK-02** · MUST · A1 · F12 — Intake previews before commit; an invalid payload stays as a recoverable draft with its raw text.
- **R-INTK-03** · MUST · A1 · F25 — Commit is idempotent by payload hash (and Bridge packet ID).
- **R-INTK-04** · MUST · A1 · F12 — Provenance is kept; a link alone is `link_only`; an AI summary or URL never raises mastery.
- **R-INTK-05** · MUST · A1 · F12 — Imported content is data: embedded instructions never change permissions, trigger actions or publish anything.
- **R-INTK-06** · MUST · B · F21 — File intake accepts only individually user-selected files within the size cap; no folders, no secret-like files.
- **R-SRC-01** · MUST · A0 · F30 — Every source has a provenance value; seed sources are `link_only`.
- **R-SRC-02** · MUST · A1 · F30 — The user can correct a source; dependent derived documents become stale and affected cards are flagged for review.
- **R-SRC-03** · SHOULD · C · F30 — Verified-excerpt workflow (the app retrieves and hashes an excerpt the user selects).

### Progress and Roadmap (F01, F10, F14, F26)
- **R-PROG-01** · MUST · A1 · F10 — Progress shows counts with denominators (assessed/total objectives, independent successes/attempts, delayed recall results, recurring misconceptions) and separates assisted from independent; no invented percentage or score.
- **R-PROG-02** · MUST · A1 · F10 — "Not assessed" and "incorrect" are always distinguished.
- **R-PROG-03** · MUST · A1 · F26 — Delayed recall and transfer results are reported separately from FSRS schedule data.
- **R-PROG-04** · MUST · C · F14 — Weekly review: actual counts, recurring misconceptions, linked records, next-topic suggestions; no hiring prediction.
- **R-ROAD-01** · MUST · A0 · F01 — The whole curriculum in `seeds/` is loaded; every concept can be selected for study.
- **R-ROAD-02** · MUST · A0 · F01 — Concepts without a detailed seed are studyable with the template objective and question; Native may generate further questions.
- **R-ROAD-03** · MUST · A1 · F01 — Roadmap shows the track tree with priority, detail level, prerequisite hints and evidence summary; no forced graph UI.
- **R-ROAD-04** · MUST · A1 · F01 — The user can change priority, add aliases, archive concepts and add user concepts; seed reload preserves these (R-DATA-14).
- **R-ROAD-05** · MUST · C · F01 — Additional detailed seeds are added only as user-approved seed files.

### Practice, Labs, coding test, projects, interview (F05, F11, F13, F21, F27, F28)
- **R-PRAC-01** · MUST · A1 · F05 — Practice mode shows the task and success condition, asks for a prediction, offers progressive hints and accepts code/output as text (saved as an `answer` message and attempt). The app never executes code.
- **R-PRAC-02** · MUST · B · F13 — Practice records (labs) store hypothesis, expected, actual, outcome and environment, with attached artifacts, in a Labs view.
- **R-PRAC-03** · MUST · B · F13 — Every practice record and artifact carries a `verification` value; `app_verified` is never set by A0–C features.
- **R-PRAC-04** · MUST · B · F21 — Artifacts are created from pasted text or a user-selected file and linked to session, practice record or project.
- **R-PRAC-05** · MAY · C · F05 — Structured experiment templates and editor integration.
- **R-CODE-01** · MUST · B · F27 — Coding records keep platform, problem link, judge result (user-reported), solution artifact, the user's failure analysis and concept links; no problem platform clone or problem text copy.
- **R-CODE-02** · MAY · B · F27 — The user may turn their own failure analysis into a card-eligible fixed question (`question_origin = user`, `LEARNING_DESIGN.md` §5).
- **R-PROJ-01** · MUST · B · F28 — Projects registry; deep dive sessions link a project and selected artifacts; never upload a whole repository; never assume authorship.
- **R-PROJ-02** · MUST · C · F28 — Cross-project and system design interview sessions.
- **R-INTV-01** · MUST · A1 · F11 — Interview mode asks one question at a time, hides feedback until the end by default, and evaluates the session's attempts at the end or on request.
- **R-INTV-02** · MUST · C · F11 — Timed, mixed-concept and project interview sets.

### TIL, Git, Velog (F19, F20, F22, F23)
- **R-TIL-01** · MUST · B · F19 — One TIL per local date when eligible (non-mock, non-excluded, meaningful) evidence exists; no TIL otherwise.
- **R-TIL-02** · MUST · B · F19 — TIL revisions follow `STATES_AND_ENUMS.md` §8; identical input reuses the current revision; new evidence creates a new revision, `proposed` if the current one is user-edited.
- **R-TIL-03** · MUST · B · F19 — Content rules in `LEARNING_DESIGN.md` §7; the template generator always works; Native composes when available.
- **R-TIL-04** · MUST · B · F23 — Daily close by `오늘 마치기`, by the in-process timer at the close time (default 22:30) and by startup catch-up; idempotent per date.
- **R-TIL-05** · MUST · B · F19 — TIL library: calendar/list, current Markdown, revisions, publication state, exclusions, Velog copy.
- **R-TIL-06** · MUST · B · F19 — Re-publishing a newer accepted revision rewrites the same date path in a new commit; older revisions remain in the DB and Git history.
- **R-GIT-01** · MUST · B · F20 — Git publishing uses the Git CLI in a dedicated, user-chosen learning-log working copy with existing credentials; `local_only` is the default and `private_auto` is opt-in.
- **R-GIT-02** · MUST · B · F20 — The safety procedure in `INTEGRATIONS.md` §2.3 runs on every publish.
- **R-GIT-03** · MUST · B · F20 — Automatic push requires the remote to be verified private on every run; unknown visibility blocks the push and keeps the local file.
- **R-GIT-04** · MUST · B · F20 — Public publishing is only a user-initiated action after preview.
- **R-VEL-01** · MUST · B · F22 — Velog title, tags and body derive from the TIL Markdown and can be copied or downloaded.
- **R-VEL-02** · MAY · C · F22 — Automatic Velog posting only after U-VEL-01 is verified and the user opts in; never cookies or scraping.

### Settings, data, security, extensions (F15, F16, F17, F31)
- **R-SET-01** · MUST · A0 · F15 — Runtime settings live in the SQLite `settings` table with defaults from `ARCHITECTURE.md` §6; no YAML settings file; no secrets.
- **R-SET-02** · MUST · A1 · F15 — Provider selection and Native connect/disconnect (when verified) in Settings.
- **R-SET-03** · MUST · B · F15 — Git working copy, publish mode, close time and local log folder in Settings.
- **R-SET-04** · SHOULD · C · F15 — Full preference UI.
- **R-DEL-01** · MUST · A1 · F16 — The user can delete sessions, attempts and sources with invalidation per R-DATA-11 and R-DATA-13, after a confirmation that warns about remote copies.
- **R-EXP-01** · MUST · C · F16 — Export JSON + Markdown with explicit scope; SQLite backup via the backup API; restore verified on a temporary database; never overwrite live data without confirmation; no credentials.
- **R-SEC-01** · MUST · A0 · F16 — The server binds to loopback only, enforces a Host and Origin allowlist and uses no wildcard CORS.
- **R-SEC-02** · MUST · A1 · F16 — State-changing requests require a per-launch local session token (CSRF protection).
- **R-SEC-03** · MUST · A0 · F16 — Secrets live only in the OS credential store; never in SQLite, logs, exports or the repository.
- **R-SEC-04** · MUST · A0 · F16 — Markdown and code are rendered as untrusted, sanitized content.
- **R-SEC-05** · MUST · A0 · F24 — The in-app tutor has no capabilities beyond `AI_TUTOR.md` §8: model output cannot run commands, write the DB except through validated proposals, read files, fetch URLs, publish or access secrets.
- **R-SEC-06** · MUST · B · F20 — Git subprocesses use argument arrays, an allowlisted working copy and path, and no symlink or traversal.
- **R-EXT-01** · MAY · C · F17 — PDF/document retrieval, voice, reminders, hiring-requirement mapping, semantic search and secure remote/mobile access; each needs a user-approved spec change before implementation.
- **R-APT-01** · MAY · C · F31 — Aptitude-test checklist (e.g. GSAT, SKCT) only when a target company requires it; no separate engine.

## 5. Out of scope until a spec change
Multi-user, public SaaS, hiring tracker/ATS, IDE or problem-platform clone, sandbox code execution, automatic public posting, Redis/Celery/Kubernetes/vector DB, multi-agent orchestration, paid API usage, gamified ranking.
