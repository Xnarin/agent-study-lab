# Implementation sequence — no fixed time cap

User chose to delegate coding and does not want a prescribed development time limit. Preserve desired capabilities, implement small verifiable slices. Study can start outside app and imported later; no phase waits on a real external credential.

## Parallel spike: SIWC
Official auth registration and minimum real response experiment, mock contract, rate-limit/credit safeguards, grading smoke tests. Keep runtime adapter independent of learning logic. User consent and account settings required for real verification. If unavailable, mark unverified and continue Bridge/Offline. Do not switch to paid API or unofficial endpoints.

## Phase A — first usable learning workspace
1. Scaffold React/Vite + FastAPI, SQLite migration, single local launcher, config and mock fixture.
2. Seed track outline and three detailed concepts; create Today and Study with mode selector, saved messages/attempts, resume/retry and direct answer flow.
3. Implement Bridge session packet/intake, Offline fixed cards and Mock tests. Add official provider when verified.
4. Add rubric validation, corrections, FSRS fixed review and auto local note. Link Knowledge concept, History original sessions, Search, simple evidence-based Progress/Roadmap. Prove full loop via test A44 subset.
5. Use real study immediately with available provider. Confirm input is not repeated, not every turn a test. No need to wait for publishing.

## Phase B — core full-day integration
1. Unified intake for selected code/output, simple labs and project records; connect existing project/algorithm practice to concepts.
2. Daily TIL generation, versioned local archive and TIL library; add git CLI private opt-in + visibility verification, manual public workflow and Velog copy. Include startup catch-up and errors.
3. Search includes labs/TIL; verify one day with multiple sessions yields one current file and no manually repeated content.

## Phase C — deeper learning and retrieval
Expand detailed curriculum, project deep dive, timed text interview, weekly mixed review, coding-test links and failed-solution analysis, resource correction workflow, progress filters, backup/restore and settings. Use evidence from actual study to prioritize. Keep all final scope without building separate mini-apps. Seven-day personal evaluation to identify friction (not a mandatory freeze). Add selected editor/file intake only if useful.

## Phase D — optional, not required for initial release
Verified Velog automatic publishing, PDFs/document retrieval, voice, secure remote/mobile access, reminders, hiring requirement mapping, semantic search, richer code integration. No claim of automatic API support without test. No separate paid API unless user later requests and consents. Avoid infra for hypothetical scale.

## Development handoff
- User chooses available development coding model; complex initial architecture and integration review can use Astra-family/high-reasoning option; smaller UI/fixtures/tests can use Sol-family if available. These are user-facing model names, not runtime dependencies, and no performance comparison performed. Tutor model chosen from actually available official provider models. Shared usage can affect both; use Mock for development.
- Before coding, inspect repository and existing files, plan without rewriting unrelated work, mark assumptions. After each phase run migrations/tests and UI smoke, list actual results. Preserve no-working-button rule and data provenance. No destructive action or actual external posting without authorization.

Suggested initial instruction to coding agent:
```
Implement Agent Study Lab using AGENTS.md and docs/MVP_SPEC.md as the starting contract. Read related detailed docs when implementing each subsystem. Build the first usable vertical slice and verify it end-to-end. Start with Bridge/Offline/Mock and investigate official ChatGPT plan authorization in parallel; don't block learning on account consent. Retain Knowledge, History, Search, Review, TIL and project/coding practice as defined. Reduce complexity, not user-facing product purpose. Use Git CLI for a dedicated private log only after explicit opt-in. Do not add an artificial time cap. Report actual tests, integration blockers and unresolved requirements. Do not fabricate completion or use paid inference by default.
```
