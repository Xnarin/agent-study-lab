# Specification index

> v4.1 · 2026-12-16 · Normative · Owns: the document map, single sources of truth, precedence, normative keywords and ID conventions.

## 1. Document map and ownership
Each subject has exactly one owner document. Other documents may summarize in one line and link; they never restate rules.

| Document | Owns (single source of truth) | Status |
|---|---|---|
| `REQUIREMENTS.md` | feature IDs, product-level requirements, phase definitions and per-phase guarantees | normative |
| `DATA_MODEL.md` | tables, columns, constraints, ID policy, derivation/invalidation | normative |
| `API.md` | endpoints, error format, idempotency per endpoint | normative |
| `STATES_AND_ENUMS.md` | every enum value and state transition | normative |
| `AI_TUTOR.md` | provider behavior, AI call contracts, evaluation, Bridge format, tutor capability boundary | normative |
| `LEARNING_DESIGN.md` | recommendation, evidence/timing/assistance, levels, review card rules, note/summary/TIL content rules | normative |
| `CURRICULUM.md` | curriculum scope, seed schema, template objective/question | normative (data in `seeds/`) |
| `UX_SPEC.md` | screens, flows, UI states | normative |
| `ARCHITECTURE.md` | stack, module boundaries, runtime, persistence/search mechanics, limits, settings keys, security mechanics | normative |
| `INTEGRATIONS.md` | Native verification track, Git procedure, Velog, daily close scheduling, cost safeguards | normative |
| `ACCEPTANCE_TESTS.md` | test IDs, traceability, phase exit criteria | normative |
| `IMPLEMENTATION_PLAN.md` | phase and milestone order, handoff prompt | normative for order |
| `HARNESS.md` | dev commands, checks, UI verification, evals, definition of done, development-agent permissions | normative for development |
| `PLANS.md` | ExecPlan rules and template | normative for development |
| `ASSUMPTIONS.md` | unverified facts (U-IDs) and planning defaults | normative register |
| `PRODUCT.md` | intent, principles, hypotheses, non-goals | informative |
| `DECISIONS.md` | decision log | informative |
| `seeds/*.yaml` | curriculum, sources, detailed concept content | normative data |
| `evals/*/cases.yaml` | evaluation datasets | normative data (labels draft until reviewed) |
| `review/` | review notes and their resolution | informative; never implementation instructions |

## 2. Precedence
When two normative documents disagree:
1. The owner document of the subject wins over any other document's mention.
2. If both claim the subject, the order is: `STATES_AND_ENUMS` > `DATA_MODEL` > `API` > `AI_TUTOR` / `LEARNING_DESIGN` / `INTEGRATIONS` / `ARCHITECTURE` / `UX_SPEC` > `REQUIREMENTS` phase table > `PRODUCT` intent.
3. Either way, the conflict is a spec bug: the development agent stops work on the affected part, records it in the ExecPlan Decision Log, finishes unaffected work, and reports it. It never edits normative docs to resolve the conflict on its own.

## 3. Normative keywords
- **MUST**: required for the phase to exit.
- **SHOULD**: expected; deviation needs a reason in the phase report.
- **MAY**: optional; implemented only when the phase plan says so or the user asks, after any required spec change.
Lower-case "must/should/may" in explanatory prose is not normative. Every normative requirement has an ID.

## 4. ID conventions
| Kind | Format | Defined in |
|---|---|---|
| feature | `F01`–`F31` | `REQUIREMENTS.md` §3 |
| requirement | `R-<AREA>-NN` | the owner document; once only |
| acceptance test | `AT-NN` | `ACCEPTANCE_TESTS.md` |
| unverified assumption | `U-<AREA>-NN` | `ASSUMPTIONS.md` |
| decision | `D-NN` | `DECISIONS.md` |
| curriculum/runtime entities | see `DATA_MODEL.md` §2 | |

Requirement areas: GEN, TODAY, STUDY, PROV, EVAL, REV, NOTE, KNOW, HIST, SRCH, INTK, SRC, PROG, ROAD, PRAC, CODE, PROJ, INTV, TIL, GIT, VEL, SET, DEL, EXP, SEC, EXT, APT (`REQUIREMENTS.md`); DATA (`DATA_MODEL.md`); API (`API.md`); AI (`AI_TUTOR.md`); LRN (`LEARNING_DESIGN.md`); CUR (`CURRICULUM.md`); UX (`UX_SPEC.md`); ARCH (`ARCHITECTURE.md`); INT (`INTEGRATIONS.md`).

## 5. Reading guide (do not read everything)
| Task | Read |
|---|---|
| any task | `AGENTS.md`, the active ExecPlan |
| schema or persistence | `DATA_MODEL.md`, `STATES_AND_ENUMS.md` |
| endpoint | `API.md` (+ the owner doc of the behavior) |
| tutor, providers, grading, Bridge | `AI_TUTOR.md` |
| Today, levels, cards, notes, TIL content | `LEARNING_DESIGN.md` |
| seeds | `CURRICULUM.md`, `seeds/` |
| UI | `UX_SPEC.md` |
| Git, Velog, Native, scheduler | `INTEGRATIONS.md` |
| tests, commands, done criteria | `ACCEPTANCE_TESTS.md`, `HARNESS.md` |
