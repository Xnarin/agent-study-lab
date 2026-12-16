# Agent Study Lab — coding agent instructions

Read `docs/MVP_SPEC.md` first. Read only the relevant detailed contracts for the feature being implemented. Preserve all product goals in `docs/PRODUCT.md`; do not implement later features by inventing new infrastructure. `docs/IMPLEMENTATION_PLAN.md` defines the sequence; `docs/DECISIONS.md` records decisions that supersede v3.

## Non-negotiable rules
1. Keep one canonical local SQLite record; notes, reviews, TIL and exports are derived from real evidence. Never count AI-written answers as learner mastery.
2. The learner can start freely, ask for a direct explanation, skip steps and return to old sessions. Do not force a form or quiz for every interaction.
3. The tutor proposes; the server validates and persists. No model-controlled shell, DB writes, publishing, secret access or arbitrary file/URL access.
4. Never silently switch to paid inference or spend extra credits. Use official ChatGPT plan integration when verified, Bridge/Offline otherwise. Mock is visibly separate.
5. Persist the learner's message before contacting the provider. Incomplete or invalid output cannot become an assessment.
6. Fixed review cards and explicit user FSRS ratings; transfer questions are separate assessments. Keep originals and correction provenance.
7. Publish only generated and approved-scope Markdown via a dedicated Git working copy. No blanket staging, force push, hard reset or public auto-post by default.
8. Implement accessible working UI; mark unconnected integrations honestly. No fictitious test results or placeholders presented as completed functionality.
9. Use migrations and deterministic tests; separate real integration tests. Protect local-only endpoints and secrets. Keep dependencies modest.
10. For each phase, report actual changed files, commands, results, blockers, remaining work and decisions. Never require real account credentials to run tests.

Start with an executable vertical slice (Today → Study → saved answer → note → review → History). Work on OAuth in parallel, not as a gate. Do not introduce a fixed development time cap. Do not delay studying until all phases complete. A missing external integration must not block local use.
