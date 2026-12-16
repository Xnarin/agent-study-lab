# Unverified assumptions and planning defaults

> v4.1 · 2026-12-16 · Normative register · Owns: every external fact or implementation assumption not yet verified (U-IDs), and the changeable planning defaults.
> Other documents cite these IDs instead of restating them. When something is verified, record date, method and evidence here and change the status; do not delete the row.

## 1. Unverified external facts
| ID | Assumption | Why it matters | How to verify | Status |
|---|---|---|---|---|
| U-NAT-01 | The user's ChatGPT plan can use "Sign in with ChatGPT" for this local personal app; registration and consent flow work for a loopback app | Native provider exists only if true | Native checklist step 1 (`INTEGRATIONS.md` §1.3) | unverified |
| U-NAT-02 | Streaming responses with a final completion event are available to this app | `turn` streaming (otherwise show on completion) | checklist step 3 | unverified |
| U-NAT-03 | A native structured-output (JSON schema) mode is available | R-AI-06 chooses native vs fenced-JSON parsing | checklist step 4; docs | unverified |
| U-NAT-04 | Which model IDs the account may use | `GET /api/models`; eval reports | checklist step 2 | unverified |
| U-NAT-05 | Plan usage shares limits with Codex/development and may consume credits; whether the user can disable extra-credit use | cost safety (R-GEN-04, R-INT-03) | official help pages + the user's account settings | unverified |
| U-GIT-01 | `gh` is installed and authenticated so `gh repo view --json visibility` can confirm privacy | automatic push (R-INT-08) | run on the user's machine in B | unverified |
| U-GIT-02 | Existing Git credentials allow non-interactive push to the chosen remote | `private_auto` mode | AT-41 with user approval | unverified |
| U-VEL-01 | Velog offers an official, stable write method that permits automated posting | automatic Velog posting (C, MAY) | official docs/terms review; separate approval | unverified; until then draft/export only |
| U-FSRS-01 | py-fsrs API and state serialization for the pinned version match `DATA_MODEL.md` (`fsrs_state_json`, `fsrs_lib_version`) | review scheduling | pin version in A0; AT-15 | unverified |
| U-SQL-01 | Bundled SQLite in the pinned Python on Windows supports FTS5 with the trigram tokenizer | optional C search index only | check in A0 scaffold, record result | unverified |
| U-WIN-01 | `keyring` has a working Windows Credential Manager backend in the pinned environment | Native token storage | A0 scaffold check | unverified |
| U-SRC-01 | Seed URLs returned HTTP 200 on 2026-12-16; their content has not been reviewed against seed claims | source reliability | the user or a later review reads them; provenance stays `link_only` | links reachable; content unreviewed |
| U-GRADE-01 | Model grading agrees with human labels well enough (R-AI-13) and the draft labels in `evals/grading/` are correct | trusting model verdicts | the user reviews labels; run grading eval on Native | labels drafted, not reviewed |
| U-LEARN-01 | The app helps this learner study better than the previous fragmented workflow | product value | seven-day personal evaluation (`ACCEPTANCE_TESTS.md` §5) | unmeasured |
| U-OAI-01 | OpenAI harness/prompting guidance used for `HARNESS.md`, `PLANS.md` and the handoff prompt (harness engineering post 2026-02-11; ExecPlans cookbook (archived recipe); prompt engineering and reasoning guides) still reflects current recommendations for the chosen coding model | harness shape | re-read when the coding model changes | read 2026-12-16; no standalone "GPT-6.3 Astra prompting guide" page was found |

## 2. Planning defaults (chosen without evidence)
Values with a key in `ARCHITECTURE.md` §6 are settings. The rest change by a small edit of the owner document. Product decisions fixed by MUST requirements (three detailed seeds, local-only publishing default, one recommended new concept) are not listed here.
| Default | Value | Where |
|---|---|---|
| daily close time | 22:30, timezone Asia/Seoul | settings |
| time budgets | 25 / 50 / 90 minutes, default 25 | settings |
| due-card cap | 40% of budget at 2 min/card | `LEARNING_DESIGN.md` §2 |
| recurring misconception | ≥ 2 attempts in different sessions within 30 days | `LEARNING_DESIGN.md` §4 |
| meaningful TIL content | learner message ≥ 20 chars, an attempt, or a practice record | `LEARNING_DESIGN.md` §7 |
| Native soft budget | 200 calls/day | `INTEGRATIONS.md` §1.2 |
| platform | desktop first, Windows local | `ARCHITECTURE.md` |
