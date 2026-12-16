# Acceptance and verification

Tests specify expected behavior, not completed results. Mock provider fixtures deterministic; real auth and publishing opt-in only. Report environment, command, pass/fail counts, untested cases, observed limitations. Use pytest for domain/API, Playwright smoke for UI; test database temporary, no personal files.

| ID | Scenario | Expected |
|---|---|---|
| A01 | Today with due reviews, active session, one new topic | resume and due shown, one recommended topic, override works |
| A02 | first-time ML lesson | explanation first permitted, no forced diagnostic |
| A03 | familiar CS diagnostic correct | independent evidence stored; skip repeated lecture |
| A04 | direct user question / 모르겠다 | helpful explanation, no exam loop |
| A05 | async mistaken as parallel | specific correction, no false promotion |
| A06 | hint/answer visible then correct | assisted result, not independent mastery |
| A07 | new application vs fixed recall | separate task/timing, no automatic FSRS rating |
| A08 | partial objectives / unassessed | correct denominators, no inflated level |
| A09 | evaluation invented quote or wrong ID | invalid proposal rejected, original answer saved |
| A10 | manual grade correction | original and reason retained, derived views refreshed |
| A11 | failed lab and user claim without output | failed/unknown remains, no invented measurement |
| A12 | refresh or restart mid-session | transcript and pending turn restored |
| A13 | provider timeout/incomplete stream | learner input preserved, no grading until valid complete |
| A14 | duplicate turn/finish requests | idempotent response; no duplicate note/card |
| A15 | FSRS rating replay / stale version | one event, correct due; reject stale update |
| A16 | answer before reveal | fixed card answer hidden; explicit skip flagged assisted |
| A17 | question answer corrected | suspend old version, new card only if needed |
| A18 | 7-day failed recall | earlier achievement retained, latest gap visible |
| A19 | bridge session import and repeated import | source roles, unknown provenance, no duplicate/false mastery |
| A20 | malformed bridge JSON | recoverable raw draft, no data loss |
| A21 | external URL only | link_only, no claimed read or mastery |
| A22 | malicious instructions in source | treated as data, no command or publication |
| A23 | History reopen/fork | exact original turns retained; new linked session |
| A24 | search `락`, `동시성`, `asyncio` | short Korean and English hits with source navigation |
| A25 | edit/delete source or note | index and dependent status updated; remote copies warning |
| A26 | prerequisite cycle | rejected; related relation allowed |
| A27 | offline / quota / unentitled | existing notes/reviews/bridge available, no paid fallback |
| A28 | mock session | clearly marked and excluded from real stats/TIL |
| A29 | two sessions same KST day / midnight | single date file, proper per-event date |
| A30 | no meaningful study | no fake TIL |
| A31 | repeat close/restart/add study | reuse or new revision by hash, manual edits preserved |
| A32 | secrets/private transcript/unverified claims | public export blocked or sanitized per policy, original safe |
| A33 | unrelated git changes/staged files | no accidental staging or commit, report blocked |
| A34 | remote public/unknown or changed branch | auto push blocked, file preserved |
| A35 | git failure, divergence, response uncertain | local data retained; no force/duplicate; reconcile |
| A36 | app off at close | next launch catch-up; not claiming scheduled success |
| A37 | Velog unsupported | copy Markdown works, Git unaffected |
| A38 | backup/export/restore fixture | consistent DB, no secrets, original unaffected |
| A39 | unauthorized localhost origin/path traversal | rejected, no secret logs |
| A40 | actual OAuth scope + model + stream | only verified account connection enables provider; separate real test |
| A41 | actual private test repo push | approved file, commit and remote confirmation; separate real test |
| A42 | project artifact and coding-test input | link to concepts; no implied authorship/execution |
| A43 | weekly progress mixed sample | denominators and evidence links; no hiring prediction |
| A44 | complete UI flow | Today→Study→finish→History/Knowledge→Review→TIL with no duplicate inputs |

## Grading smoke cases
Create fixtures using detailed seeds and freeze rubrics before model call. Minimum 10 answers spanning correct paraphrase, partial, misleading, unknown, assisted and out-of-scope. Example expected results (human-reviewed before experiment): process/thread exact distinction correct; thread has independent heap incorrect; omits private stack partial; concurrency distinguished from parallel correct; async always starts threads incorrect; correct definition after answer shown correct but assisted; ML training vs inference correct; inference always updates weights incorrect; validation confusion partial; ambiguous prompt unassessed. Record raw outputs, objective verdict, quote validity, assistance gating, model and prompt version, confusion matrix, disagreement notes. Provisional acceptance: zero false independent promotion on assisted/AI-only cases; at least 8/10 categorical agreement on fixed pilot set before trusting auto proposals, otherwise mark grading review-only and improve. This small sample is a smoke check, not proof of reliability.

## Personal learning evaluation
Use immediately when first slice works. After seven days of actual use, compare friction (app switches, repeat inputs, minutes managing records) and evidence (delayed recall/transfer, recurring misconceptions, corrections, TIL accuracy). Ask whether tool removed the original problem. Observe counts and sample sizes, not generalized causal claims. No mandatory development stop or hard cap; prioritize fixes that remove friction. Never count number of posts or AI-generated notes as skill.
