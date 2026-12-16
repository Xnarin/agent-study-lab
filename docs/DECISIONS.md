# Decision log

> v4.1 · 2026-12-16 · Informative (not normative) · Owns: the record of product and spec decisions with rationale. The normative result of each decision lives in the document named in "Where".
> If this log and a normative document disagree, the normative document wins and the log is corrected.

| ID | Date | Decision | Rationale | Where |
|---|---|---|---|---|
| D-01 | 2026-12-16 | Keep the full v4 feature scope; no development time cap; reduce implementation complexity and clarify the spec instead of removing features | user decision | `REQUIREMENTS.md` §3 |
| D-02 | 2026-12-16 | Phases are A0, A1, B, C. A0 verifies the core loop first; it does not shrink the final MVP. v4 optional-extension items (old fourth phase) moved to C as MAY items needing a spec change | user decision; review C3 | `REQUIREMENTS.md` §2 |
| D-03 | 2026-12-16 | Providers: Native, Bridge, Offline, Mock with a behavior matrix; Native verification is an independent track | user decision; review C1 | `AI_TUTOR.md` §2, `INTEGRATIONS.md` §1 |
| D-04 | 2026-12-16 | Bridge default is a session-level packet export and one result import; per-turn copying is a C MAY item | user decision | `AI_TUTOR.md` §7 |
| D-05 | 2026-12-16 | Offline never fabricates AI replies or evaluations; it supports viewing, review, saving answers, pending evaluation and labeled self-assessment | user decision; review C1 | `AI_TUTOR.md` §2.1 |
| D-06 | 2026-12-16 | Conversation (`turn`, plain text) and evaluation (`evaluate`, structured) are separate calls; evaluation only at trigger points; no automatic AI retries | user decision; review C2 | `AI_TUTOR.md` §1, §4, §5 |
| D-07 | 2026-12-16 | Overall verdict is derived by the server from objective verdicts; the model never decides assistance or scheduling | determinism; audit | `AI_TUTOR.md` §5.3 |
| D-08 | 2026-12-16 | Objectives are entities with stable string IDs; curriculum uses string PKs; runtime entities use prefixed ULIDs; question versions use `<key>@<version>` | user decision; review C4-a, C4-f | `DATA_MODEL.md` §2 |
| D-09 | 2026-12-16 | A review card is one fixed question key; objectives are grading units only | user decision; review C4-b | `LEARNING_DESIGN.md` §5 |
| D-10 | 2026-12-16 | Session summaries (per session) and concept notes (per concept, cumulative) are separate revisioned documents; current = highest accepted revision; same pattern for TIL | user decision; review C4-c, C4-g | `DATA_MODEL.md`, `STATES_AND_ENUMS.md` §8 |
| D-11 | 2026-12-16 | Required core tables: `session_concepts`, `turn_requests`, `request_log`, `derived_evidence` | user decision; review C4-d, C4-e, C4-g | `DATA_MODEL.md` §3 |
| D-12 | 2026-12-16 | Staleness is derived from `derived_evidence.invalidated_at`; no stale column on documents | review C4-g | `DATA_MODEL.md` §4 |
| D-13 | 2026-12-16 | Verification labels separate app-verified from user-submitted and user-reported results; no current feature sets `app_verified` | user decision; review C5-b | `STATES_AND_ENUMS.md` §5 |
| D-14 | 2026-12-16 | Settings live in SQLite; no YAML settings file | review m2 | `ARCHITECTURE.md` §6 |
| D-15 | 2026-12-16 | Timezone is a setting (default Asia/Seoul); TIL rows store the timezone they used | review C5-b | `DATA_MODEL.md` R-DATA-04 |
| D-16 | 2026-12-16 | Single sources of truth per subject and a precedence order; agents stop and report conflicts instead of editing specs | user decision; review C5 | `INDEX.md`, `AGENTS.md` |
| D-17 | 2026-12-16 | Curriculum and detailed seeds are data files validated by `scripts/check_spec.py` | user decision; review M3 | `CURRICULUM.md`, `seeds/` |
| D-18 | 2026-12-16 | Review is its own screen, not a Study mode | review m1 | `UX_SPEC.md` §5 |
| D-19 | 2026-12-16 | Idempotency is mandatory only for listed scopes; Host/Origin checks in A0, CSRF token in A1 | review M5 | `API.md`, `ARCHITECTURE.md` §7 |
| D-20 | 2026-12-16 | Development harness: short AGENTS.md map, ExecPlans, one command entry point, mechanical checks with remediation messages, Playwright flows, eval datasets, explicit agent permissions; fix recurring problems in tests/tools/spec, not prompts; no extra infrastructure now | user request; OpenAI harness engineering and ExecPlans guidance (U-OAI-01) | `HARNESS.md`, `PLANS.md` |
| D-21 | 2026-12-16 | Git publishing via Git CLI in a user-chosen dedicated repository; Velog draft/export by default with separate verification for automatic posting | user decision (unchanged from v4) | `INTEGRATIONS.md` §2, §3 |
| D-22 | 2026-12-16 | An answer is an explicit submission to a presented question; free messages are never graded retrospectively | review C4-g, M4 | `REQUIREMENTS.md` R-STUDY-11 |
