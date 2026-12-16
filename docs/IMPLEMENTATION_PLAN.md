# Implementation plan

> v4.1 · 2026-12-16 · Normative for order · Owns: phase order, milestone order inside each phase, cross-phase dependencies, the handoff prompt.
> Scope per phase: `REQUIREMENTS.md` §3. Tables per phase: `DATA_MODEL.md` headings. Endpoints per phase: `API.md`. Exit criteria: `ACCEPTANCE_TESTS.md` §3. No development time cap.

## 1. Order
```
A0 ──► A1 ──► B ──► C
 └─ Native verification track (parallel, any time after A0 milestone 3; never a gate)
```
Start studying with the app as soon as A0 exits; studying before that can happen in ChatGPT and be imported in A1.

## 2. A0 — core learning loop
1. **Scaffold + harness**: backend/frontend skeleton, `scripts/dev.py` commands (`HARNESS.md` §2), pinned versions, temporary-DB test fixture, Mock provider skeleton, architecture tests (§4.2). Fill `AGENTS.md` → Repository layout / Commands / Pinned versions. Observable: `dev.py check`, `test`, `e2e` run (even with one smoke test).
2. **Schema + seeds**: A0 migrations; seed loader with template objective/question (R-CUR-06) and idempotent reload. Observable: AT-53, AT-57, AT-76.
3. **Sessions and turns**: sessions, messages, turn requests (Mock streaming, Offline no-turn), actions, restore, idempotency. Observable: AT-12, AT-13, AT-14, AT-77.
4. **Assessment**: questions/presentation, answer submission, assistance/timing, self-assessment, Mock evaluation validation. Observable: AT-05, AT-06, AT-08, AT-09, AT-47, AT-48, AT-62.
5. **Finish + derived docs**: template summary, cumulative concept note, card creation, derived evidence. Observable: AT-49, AT-50, AT-52.
6. **Review**: FSRS wrapper (pinned py-fsrs), review screen. Observable: AT-15, AT-16, AT-17, AT-07.
7. **Today, History, minimal concept page, Settings**: Observable: AT-01, AT-23, AT-55, AT-74.
8. **A0 e2e loop and security basics**: AT-44, AT-45, AT-02, AT-39, AT-72, AT-27, AT-28. Exit.

## 3. A1 — first complete workspace
1. AI call pipeline (`ai_calls`, structured-output parsing, no auto-retry) with Mock for all call kinds.
2. Bridge packet + Intake (preview/commit/drafts) + sources. AT-19, AT-20, AT-21, AT-22, AT-73.
3. Remaining modes: deep_dive, practice, interview, check question. AT-03, AT-63, AT-64.
4. Corrections, deletion, stale marking, note editing/proposals. AT-10, AT-25, AT-51, AT-70.
5. Knowledge (full), Roadmap, Progress, Search, History filters. AT-24, AT-65, AT-66, AT-67, AT-68, AT-69.
6. CSRF token, Settings for providers, Native UI states with Mock stand-in. AT-71, AT-75, AT-46, AT-56.
7. Grading/tutor eval runners (Mock). AT-61. Exit.

## 4. B — complete daily workflow
1. Projects, practice records, artifacts (text + selected file). AT-11, AT-42, AT-58, AT-82.
2. TIL generation, revisions, library, Velog draft. AT-29, AT-30, AT-31, AT-32, AT-37.
3. Local file + Git publishing (temporary bare repos in tests), visibility check. AT-33, AT-34, AT-35, AT-54.
4. Daily close timer and catch-up; search over labs/TIL; full-day e2e. AT-36, AT-60. Exit. AT-41 only with user approval.

## 5. C — deeper use
Weekly review, export/backup/restore, timed/mixed and project interviews, curriculum expansion workflow, richer source inspection, full settings; MAY items only after a user-approved spec change. AT-38, AT-43, AT-78–AT-81.

## 6. Native verification track
ExecPlan `native-verification.md`. Read the current official docs (`INTEGRATIONS.md` §1.1), implement the auth adapter and `providers/native` behind the interface, run the checklist §1.3 **with the user** (real sign-in, real calls), record evidence in `ASSUMPTIONS.md`. Until checks pass, Native stays disabled. No deadline.

## 7. Handoff prompt (for the coding agent)
Short on purpose; the repository holds the rest.

```
Goal: implement Agent Study Lab phase A0 so that the core learning loop works in the real app
(Today → Study (Offline/Mock) → answer → self/pending evaluation → finish → History → concept page → Review).

Start: read AGENTS.md. Create docs/exec-plans/active/A0-core-loop.md from docs/PLANS.md and keep it current.
Done when: every A0 test in docs/ACCEPTANCE_TESTS.md passes, `python scripts/dev.py check` passes,
and you have run the app and looked at Today, Study, Review and History yourself.

You decide implementation details (structure, libraries within ARCHITECTURE.md, UI components).
Work autonomously: implement, test, read failures, fix, repeat. Ask me only for the "Must ask" cases in
docs/HARNESS.md §7. If two documents conflict or a requirement is unclear, stop that part, record it in the
ExecPlan Decision Log, finish the rest, and report.

Report: changed files, commands and results, AT IDs passing/failing, deviations, open questions.
```
Use the same prompt for later phases with the phase name, its ExecPlan name and its loop description changed.
