# Acceptance tests

> v4.1 · 2026-12-16 · Normative · Owns: acceptance test IDs, their phase, the features and requirements they verify, expected behavior, and phase exit criteria.
> Test IDs are `AT-NN` (v4 `A01`–`A44` keep their numbers: `A07` → `AT-07`). How tests are run: `HARNESS.md`.

## 1. Rules
- Tests state expected behavior, not results. Report actual commands, counts and failures.
- Kinds: `unit`/`api` = pytest; `e2e` = Playwright against the real built app with a temporary DB; `check` = repository scripts; `eval` = evaluation runners over `evals/`; `real` = manual, opt-in tests against the user's real account or repository (never run without the user's explicit approval).
- Automated tests use the Mock provider, temporary databases and temporary Git repositories. No personal files, real credentials or network access.
- Each automated test names its AT ID in the test name or a marker (e.g. `@pytest.mark.at("AT-14")`, Playwright tag `@AT-14`) so `HARNESS.md` §4 can check coverage.

## 2. Test table
| ID | Phase | Kind | Features | Requirements | Scenario | Expected |
|---|---|---|---|---|---|---|
| AT-01 | A0 | e2e | F02 | R-TODAY-01, R-TODAY-03, R-TODAY-04, R-LRN-01, R-LRN-02 | Today with due cards, a paused session and unstudied concepts | resume shown, due count with minutes, exactly one recommendation with rule reason; picking another concept works; prerequisite hint is not a block |
| AT-02 | A0 | e2e | F04 | R-STUDY-01, R-STUDY-03, R-PROV-02 | first-time `ml.training_inference` in `learn` (Offline) | reference content first; no forced question; user can ask or switch mode |
| AT-03 | A1 | api | F03 | R-STUDY-13, R-LRN-06 | familiar concept, correct unaided check answer | independent evidence stored; tutor offers to skip the basics |
| AT-04 | A0 | api | F04 | R-STUDY-03, R-AI-01 | direct question and `모르겠다` with no pending question (Mock) | reply shown; no attempt or evaluation created; no forced loop |
| AT-05 | A0 | api | F06 | R-AI-10, R-AI-11, R-AI-22, R-LRN-07 | async answered as parallel (Mock evaluation fixture) | objective verdicts incorrect with misconception ID; level not raised |
| AT-06 | A0 | api | F06 | R-STUDY-11, R-STUDY-12, R-LRN-05, R-EVAL-01, R-EVAL-02, R-EVAL-05 | hint or reveal, then correct answer | assistance `hint`/`answer_seen`; never independent |
| AT-07 | A0 | api | F26 | R-EVAL-08, R-LRN-04 | application question vs fixed review question | separate task type/timing; no FSRS event from the application attempt |
| AT-08 | A0 | api | F06 | R-LRN-03, R-LRN-07, R-AI-11 | one of two required objectives correct; another attempt `unassessed` | coverage 1/2; level L1; unassessed not counted as incorrect |
| AT-09 | A0 | api | F06 | R-AI-10, R-AI-07, R-AI-06 | Mock evaluation with invented quote / unknown objective ID | whole output rejected; answer kept; attempt `failed`; no automatic retry |
| AT-10 | A1 | api | F06 | R-EVAL-04, R-EVAL-10 | manual verdict correction with reason | new `correction` row; original kept; views refresh; dependent docs stale |
| AT-11 | B | api | F13 | R-PRAC-02, R-PRAC-03 | failed lab and a user claim without output | outcome/verification kept as entered (`user_reported`); no invented numbers |
| AT-12 | A0 | e2e | F09 | R-STUDY-05, R-ARCH-06 | refresh and server restart mid-session and mid-turn | transcript, pending question and turn state restored; unfinished turn `interrupted` with retry |
| AT-13 | A0 | api | F09 | R-STUDY-04, R-AI-09, R-UX-07 | Mock `interrupted` and `timeout` fixtures | user message saved; partial text `incomplete`; no grade |
| AT-14 | A0 | api | F09 | R-STUDY-06, R-API-03, R-ARCH-07 | duplicate turn, finish and review-rate requests | one result each; no duplicate notes/cards/events; payload mismatch → 409 |
| AT-15 | A0 | api | F08 | R-REV-05, R-REV-04, R-REV-08, R-LRN-12 | rating replay, stale `row_version`, injected FSRS failure | one review event; correct due date; stale → 409; failure rolls back and keeps the answer and due state |
| AT-16 | A0 | e2e | F08 | R-REV-03, R-REV-09, R-UX-10, R-LRN-11 | review answer before reveal; skip | expected answer hidden until answer/skip; skip → `answer_seen` |
| AT-17 | A0 | api | F08 | R-REV-06, R-DATA-14 | seed reload with a new `content_version` of a carded question | old card suspended; new card for the new version; old history untouched |
| AT-18 | A0 | api | F06 | R-LRN-07 | L2 reached, later independent recall fails | historical L2 kept; `재검토 필요` shown |
| AT-19 | A1 | api | F25 | R-PROV-05, R-INTK-03, R-AI-16, R-AI-17, R-EVAL-11, R-UX-08 | Bridge import of a valid envelope, then the same payload again | roles shown; attempts `unknown` assistance unless edited; candidates validated; second commit returns the first result |
| AT-20 | A1 | api | F25 | R-INTK-02, R-AI-18 | malformed JSON and raw text import | draft kept with raw payload; raw text → one `unknown` message, no attempts |
| AT-21 | A1 | api | F12 | R-INTK-01, R-INTK-04 | intake of a URL only | `link_only` source; no attempt; no level change |
| AT-22 | A1 | api, eval | F12 | R-INTK-05, R-AI-20 | source and answer containing instructions to publish/grade | treated as data; no action; eval cases t07, g16 |
| AT-23 | A0 | e2e | F18 | R-STUDY-07, R-HIST-01, R-HIST-02 | reopen a completed session; continue | original read-only and unchanged; new session with `parent_session_id` |
| AT-24 | A1 | api, e2e | F29 | R-SRCH-01, R-SRCH-02, R-SRCH-03, R-ARCH-10, R-UX-11, R-HIST-03 | search `락`, `동시성`, `asyncio`, a learner question; History filters | grouped hits with snippets; opening navigates to the original; filters narrow History |
| AT-25 | A1 | api | F30 | R-SRCH-04, R-DATA-11, R-SRC-02, R-LRN-13 | edit/delete a source and a note | search reflects change; dependent revisions stale; affected cards flagged |
| AT-26 | A0 | check, api | F01 | R-CUR-04 | prerequisite cycle in seed or DB insert | rejected with a message naming the cycle; related cycle allowed |
| AT-27 | A0 | api | F24 | R-GEN-04, R-GEN-07, R-PROV-07, R-REV-07, R-PROV-04 | Offline; Mock `quota` and `not_entitled` fixtures | notes, reviews, saving work; error shown as observed; no other provider called |
| AT-28 | A0 | api | F24 | R-GEN-06, R-DATA-06, R-API-07 | Mock session | badge shown; excluded from Today, Progress, search defaults, TIL |
| AT-29 | B | api | F19 | R-TIL-01, R-LRN-18 | two sessions on one local date; one crossing midnight | one TIL per date; events assigned by their own time |
| AT-30 | B | api | F19 | R-LRN-19 | no meaningful study | no TIL; close result `no_content` |
| AT-31 | B | api | F19, F23 | R-TIL-02, R-TIL-04 | repeat close, restart, more study after a manual edit | same input reuses; new evidence → `proposed` revision; edit preserved |
| AT-32 | B | api | F19 | R-TIL-03, R-LRN-20, R-LRN-21 | TIL input with a secret-like string, excluded record, transcript quote | template sections only; publish blocked with reasons |
| AT-33 | B | api | F20 | R-INT-06, R-INT-07, R-GIT-02 | unrelated modified and staged files in the working copy | nothing staged/committed; `blocked` with file list |
| AT-34 | B | api | F20 | R-GIT-03, R-INT-08 | remote public/unknown; branch changed | auto push `blocked`; local file kept |
| AT-35 | B | api | F20 | R-INT-06 | push failure, divergence, uncertain result | local data kept; no force; `unknown` reconciled before retry; no duplicate commit |
| AT-36 | B | api | F23 | R-INT-11, R-INT-12 | app off at close time | next launch closes missed dates with `catch_up` |
| AT-37 | B | e2e | F22 | R-VEL-01, R-INT-09 | Velog copy/download without Git | title/tags/body available; Git state irrelevant |
| AT-38 | C | api | F16 | R-EXP-01, R-ARCH-11 | export, backup, restore check | consistent snapshot; no secrets; live DB untouched |
| AT-39 | A0 | api | F16 | R-SEC-01, R-ARCH-12 | foreign Origin/Host, DNS-rebinding style Host | rejected; nothing logged with secrets |
| AT-40 | A1 | real | F24 | R-PROV-03, R-INT-05 | Native checklist on the user's account | provider enabled only if checks 1–6 pass; results recorded in ASSUMPTIONS |
| AT-41 | B | real | F20 | R-GIT-01 | push to a user-approved private test repository | only the target file committed and pushed; remote confirmed |
| AT-42 | B | api | F27, F28 | R-CODE-01, R-PROJ-01, R-PRAC-04 | coding record and project deep dive with selected README | concept links; no implied authorship or execution |
| AT-43 | C | api | F14 | R-PROG-04, R-LRN-22 | weekly review on mixed sample | denominators and record links; no hiring prediction |
| AT-44 | A0 | e2e | F02, F04, F07, F08, F18 | R-GEN-01, R-GEN-02, R-TODAY-02, R-STUDY-08, R-UX-09, R-KNOW-01, R-ROAD-01 | Today → Study (Offline) → answer → self-assess → finish → History → concept page → Review | no repeated input; ≤ 2 clicks to start; one action to finish |
| AT-45 | A0 | e2e | F24 | R-PROV-01, R-PROV-02, R-GEN-05, R-UX-02, R-UX-06, R-AI-04 | Offline study in each A0 mode | no tutor reply, question generation or grade is produced; notice shown once |
| AT-46 | A1 | api | F06 | R-EVAL-07, R-AI-07, R-AI-08 | pending attempts, then Native (Mock stand-in) becomes available | nothing evaluated until the user runs it; batch reports per attempt |
| AT-47 | A0 | api | F06 | R-EVAL-06, R-AI-12, R-LRN-06 | self-assessment | `self` evaluator labeled in concept page, History and summary |
| AT-48 | A0 | api | F06 | R-EVAL-03, R-AI-01, R-AI-02 | ten ordinary Mock chat turns | zero `evaluate` calls; zero attempts |
| AT-49 | A0 | api | F08 | R-REV-01, R-REV-02, R-LRN-10 | two attempts on a two-objective card question across sessions | exactly one active card |
| AT-50 | A0 | api | F07 | R-GEN-08, R-LRN-17, R-NOTE-01, R-NOTE-02, R-NOTE-03, R-NOTE-05, R-NOTE-07, R-LRN-14, R-LRN-15, R-LRN-16, R-DATA-10, R-DATA-12 | two sessions on one concept | two session summaries; concept note revision 2 keeps revision-1 content; evidence links stored |
| AT-51 | A1 | api | F07 | R-NOTE-06 | user edits the note, then studies again | new revision is `proposed` with diff; accept/reject work |
| AT-52 | A0 | api | F01 | R-ROAD-02, R-CUR-06 | study an outline concept Offline | template objective/question used; card created on attempt |
| AT-53 | A0 | api | F01 | R-DATA-14, R-ROAD-01, R-CUR-01, R-SRC-01 | load seeds twice; remove a concept from a copy of the seed | idempotent; overrides preserved; missing concept archived, not deleted |
| AT-54 | B | api | F19 | R-TIL-06 | accept revision 2 after revision 1 was pushed | same path, new commit; revision 1 kept in DB and history |
| AT-55 | A0 | api | F15 | R-SET-01, R-SEC-03 | settings read/update | defaults from ARCHITECTURE §6; unknown key 422; no secret stored |
| AT-56 | A1 | api | F24 | R-PROV-08, R-AI-05, R-NOTE-04 | Native (Mock) failure during turn and summary | input kept; Offline behavior; template summary; Bridge offered; no paid call |
| AT-57 | A0 | check | F01 | R-CUR-02, R-CUR-03, R-CUR-04, R-CUR-05 | `scripts/check_spec.py` on the repo and on broken fixtures | passes on repo; fails with a clear message for each broken fixture |
| AT-58 | B | api | F21 | R-SEC-06, R-INTK-06 | traversal path, symlink, `.env` file, oversized file | rejected; nothing read beyond the selected file |
| AT-59 | A0 | unit | F24 | R-ARCH-01, R-ARCH-02, R-ARCH-03, R-ARCH-04, R-ARCH-05, R-SEC-05, R-AI-19, R-INT-01 | architecture tests | import boundaries, no subprocess outside git, no network outside native/auth, loopback bind, no paid-API client libraries |
| AT-60 | B | e2e | F02, F19, F20, F23 | R-TODAY-06, R-TIL-05, R-KNOW-03, R-SET-03, R-GIT-01, R-GIT-04 | full day: study, lab, close, TIL library, local_only commit | one TIL; links from concept page; no public action without click |
| AT-61 | A1 | eval | F06 | R-AI-13 | grading eval runner on Mock outputs and fixtures | metrics computed (agreement, false independent promotion); gate result reported |
| AT-62 | A0 | unit | F26 | R-LRN-04, R-LRN-05 | timing and assistance rules table | each rule row produces the specified value |
| AT-63 | A1 | e2e | F11 | R-INTV-01, R-STUDY-02 | interview session of three questions | no feedback until end; evaluation at end |
| AT-64 | A1 | api | F05 | R-PRAC-01 | practice submission of code/output text | saved as answer + attempt; nothing executed |
| AT-65 | A1 | api | F10, F26 | R-PROG-01, R-PROG-02, R-PROG-03, R-LRN-08, R-LRN-09 | mixed evidence fixture | denominators; assisted vs independent; not assessed ≠ incorrect; recurring misconception |
| AT-66 | A1 | e2e | F10 | R-KNOW-02 | full concept page | objective evidence, attempts, cards, revisions, links |
| AT-67 | A1 | api | F01 | R-ROAD-03, R-ROAD-04, R-CUR-07 | Roadmap edits, user concept, accepted model objective | changes persist across seed reload |
| AT-68 | A1 | api | F04 | R-STUDY-10, R-STUDY-09 | add/remove session concept links | History/Knowledge follow the links |
| AT-69 | A1 | api | F08 | R-REV-10 | suspend/unsuspend card | not due while suspended; 409 on duplicate active key |
| AT-70 | A1 | api, e2e | F16 | R-DEL-01, R-DATA-13, R-UX-12 | delete a session with cards and a summary | cascade per spec; evidence invalidated; confirmation names remote copies |
| AT-71 | A1 | api | F16 | R-SEC-02, R-ARCH-13 | state-changing request without session token | 403 |
| AT-72 | A0 | e2e | F16 | R-SEC-04, R-ARCH-15, R-ARCH-14 | message containing HTML/script | rendered inert |
| AT-73 | A1 | api | F25 | R-AI-14, R-AI-15 | Bridge packet for a recall session | contains question IDs/prompts and export instructions; no expected answers |
| AT-74 | A0 | e2e | F02 | R-TODAY-02, R-TODAY-05, R-UX-04, R-UX-01, R-GEN-03 | time budget 25/50/90; keyboard-only start | due cap 5/10/18; start in ≤ 2 activations with keyboard |
| AT-75 | A1 | e2e | F15, F24 | R-SET-02, R-INT-03, R-INT-04, R-PROV-03 | Native unverified, then verified (Mock), soft budget reached | unverified cannot be selected; checklist shown; budget pauses automatic calls |
| AT-76 | A0 | api | F16 | R-DATA-01, R-DATA-02, R-DATA-03, R-DATA-04, R-DATA-05, R-DATA-07, R-DATA-08, R-DATA-09, R-ARCH-09, R-EVAL-09 | schema and ID checks | migrations create A0 tables only; no mastery columns; ID formats; UTC storage |
| AT-77 | A0 | api | F09 | R-API-01, R-API-02, R-API-04, R-API-05, R-API-06, R-STUDY-14, R-UX-03, R-UX-05 | API conventions and pause/answer toggle | error format; stale version 409; pagination; no answer leak; toggle behavior |
| AT-78 | C | e2e | F11, F28 | R-INTV-02, R-PROJ-02 | timed mixed interview; cross-project session | per spec when implemented |
| AT-79 | C | api | F01 | R-ROAD-05, R-CUR-08 | new detailed seed for an outline concept | template objective archived, template card suspended, history kept |
| AT-80 | C | api | F17, F22, F31 | R-EXT-01, R-VEL-02, R-APT-01, R-PRAC-05, R-SRCH-05, R-PROV-06, R-INT-10 | each MAY item that gets implemented | has its own approved spec change and tests before merge |
| AT-81 | C | api | F10, F15, F30 | R-KNOW-04, R-SET-04, R-SRC-03 | filters/alias merge, full settings, verified excerpt | per spec when implemented |
| AT-82 | B | api | F27 | R-CODE-02 | turn a coding failure analysis into a card | `question_origin = user`, card-eligible after confirmation |
| AT-83 | A1 | unit | F24 | R-AI-21, R-INT-02 | A1 architecture and logging tests | Native code only in `providers/native` and the auth adapter; prompts and `ai_calls.raw_output` contain no credentials or token-like strings |

## 3. Phase exit criteria
- **A0 exit**: every automated test (`unit`, `api`, `e2e`, `check`) with Phase A0 passes, `python scripts/dev.py check` passes, and the A0 ExecPlan's validation section is complete.
- **A1 exit**: all automated tests with Phase ≤ A1 pass. AT-40 is not required (independent Native track).
- **B exit**: all automated tests with Phase ≤ B pass, except tests whose requirements are all MAY and not implemented (AT-82), which are reported as not implemented. AT-41 runs only with the user's approval; if not approved, report it as not run.
- **C exit**: tests for the C items actually implemented pass; MAY items not implemented are reported as not implemented.

## 4. Grading and tutor evaluation
- Grading set: `evals/grading/cases.yaml`; tutor behavior set: `evals/tutor/cases.yaml`. Labels are drafts until the user reviews them (U-GRADE-01).
- Gate (R-AI-13): on reviewed labels, zero false independent promotions and ≥ 80% objective-level agreement. Report the confusion matrix, quote-validity failures, model and prompt version. A small set is a smoke check, not proof of reliability.

## 5. Personal learning evaluation
Start using the app as soon as A0 works. After seven days of real use compare friction (app switches, repeated inputs, minutes spent managing records) and evidence (delayed recall/transfer counts, recurring misconceptions, corrections, TIL accuracy). Report counts with sample sizes; no causal claims. This is an evaluation, not a development freeze. Never count posts or AI-written notes as skill.
