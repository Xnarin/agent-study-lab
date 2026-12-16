# v4 decisions and outstanding verification

Based on v3 (726 lines), user review and subsequent conversation. This file supersedes older conflicting decisions. No actual app implementation or account/repo verification has been performed.

| Review item | Decision and rationale |
|---|---|
| development cap and deadline | declined by user; no day/hour ceiling; phase ordering and usable slices remain |
| studying after app completion | rejected; learn now, first slice used immediately, external intake supported |
| OAuth as prerequisite | replaced by parallel spike; session Bridge and Offline genuine fallbacks |
| shared quota | accepted; external allowance/credits controls, mock tests, no paid fallback |
| Bridge per turn | optional; default session packet + final export to reduce copying; imported evidence marked |
| Git REST/PAT/outbox | replaced with dedicated git CLI and compact persistent status; conflict safe, private visibility must be verified |
| defer TIL indefinitely | rejected; TIL and private push are core Phase B; automatic local note in A |
| manual weekly Velog article | not mandatory; auto Markdown and copy, optional article, automatic posting only after verification |
| too many assessment states | simplify persisted attempts; derive mastery and retention, preserve evidence/task type/assistance/timing |
| FSRS alternative on failure | removed; transactional rollback and retry, fixed card vs transfer separated |
| Knowledge/History/Progress | retain basic read-only views in A; no duplicated inputs, search added |
| F18/F25 duplication | one Intake plus History feature; source and bridge provenance retained |
| daily topic conflict | one new topic default, due review first, optional extra subjects |
| mobile inconsistency | desktop local only initially; responsive not mobile remote availability |
| TIL revisions | unique(date,revision) + current accepted version, preserve edits; not unique date alone |
| settings | YAML non-secret settings + minimal UI; full preferences later |
| aptitude/coding/project | coding test and Project Deep Dive P0; aptitude only if target company requires, optional checklist |
| monolithic PRD | role-specific docs plus MVP_SPEC/AGENTS; consolidated version generated from same text |
| older history request | raw sessions, concept-linked cumulative records, unified KO/EN search, resume/fork |
| close time inconsistent | chosen 22:30 KST, configurable and manual close; replaces v3 23:30 |
| public safety | local default, private auto only after opt-in and verify, manual public; no automatic public mode in initial scope |

## Open items for implementation, not reasons to block design
- Actual SIWC registration, user entitlement, streaming parameters/structured output, credit controls, available models and shared allowance. Official docs checked; user account not tested. If no provider, Bridge still manual and less seamless.
- Real repository configuration, branch, visibility verification and Git credentials, conflict/retry behavior; no actual upload authorized here.
- Velog external write support and policy unclear, copy/export only until verified.
- Grading and learning outcome not measured. Pilot rubric cases and seven-day delayed practice required to learn whether it helps this user.
- Whether mobile review is worth supporting after desktop use. No need to decide now.
- Additional details of domain choice, target hiring processes and project selection remain user-driven; curriculum editable.
