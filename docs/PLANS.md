# ExecPlans

> v4.1 · 2026-12-16 · Normative for development work · Owns: when an ExecPlan is required, where it lives, how progress and decisions are recorded, and the template.
> Adapted from OpenAI's "Using PLANS.md for multi-hour problem solving" (Codex cookbook).

## 1. When
- Required: each phase (A0, A1, B, C), the Native verification track, and any task that touches more than one subsystem, changes the schema, or is expected to take more than a few hours.
- Not required: small fixes and single-file changes; a short checklist in the report is enough.

## 2. Where and lifecycle
- Active: `docs/exec-plans/active/<phase-or-track>-<short-slug>.md` (e.g. `A0-core-loop.md`, `native-verification.md`).
- When finished: fill **Outcomes & Retrospective**, then move the file to `docs/exec-plans/completed/`.
- Shortcuts with a known ceiling: `docs/exec-plans/tech-debt-tracker.md`.

## 3. Rules
- An ExecPlan is a living document. Update it at every stopping point; someone with only the repository and this plan must be able to resume the work.
- Reference spec IDs (`R-…`, `AT-…`, `U-…`) and file paths instead of copying spec text. Do not restate requirements; state how this plan satisfies them.
- Plan by milestones that each end in something observable (a command output, a passing AT ID, a screen).
- Proceed from milestone to milestone without asking for "next steps"; stop only for the cases in `HARNESS.md` §7 "Must ask".
- Record surprises and decisions when they happen, not at the end. A decision that would change normative docs is a proposal for the user, not a decision.
- Commit the plan together with the work it describes.

## 4. Template
```md
# <Short, action-oriented description>

Phase/track: <A0 | A1 | B | C | native-verification> · Started: <YYYY-MM-DD> · Status: active

## Purpose / Big Picture
What the user can do after this plan that they could not before. Requirement/feature IDs in scope.

## Progress
- [ ] (YYYY-MM-DD HH:MMZ) milestone or step
- [x] (YYYY-MM-DD HH:MMZ) completed step — evidence (command, AT IDs)

## Surprises & Discoveries
- Observation: …
  Evidence: …

## Decision Log
- Decision: …
  Rationale: …
  Date/Author: …

## Outcomes & Retrospective
Filled at the end: what was achieved, AT results, what remains, what to change in the harness.

## Context and Orientation
Relevant files/modules, current state, spec sections that govern this work.

## Plan of Work
Milestones in order, each with its observable result.

## Concrete Steps
Commands to run (from `AGENTS.md` → Commands) and what output to expect.

## Validation and Acceptance
AT IDs that must pass; manual checks (e.g. screens to look at).

## Idempotence and Recovery
How to re-run steps safely; how to recover from a half-finished migration or seed.

## Artifacts and Notes
Short excerpts of outputs/logs worth keeping.

## Interfaces and Dependencies
New modules, public functions, endpoints, dependencies (with versions) introduced by this plan.
```
