# Product intent

> v4.1 · 2026-12-16 · Informative intent · Owns: the user, the problem, principles, success hypotheses and non-goals. Normative requirements derived from this intent live in `REQUIREMENTS.md`.

## User and problem
Single user: a computer science student preparing for 2027 H1 hiring at Korean large enterprises, affiliates and mid-size companies as a non-finance AI Agent Engineer, Applied AI or AI Backend engineer. Industry is still open. Existing implementation experience has not always turned into independent explanation; recent interviews exposed gaps in recall and technical reasoning. The user chooses which past projects to keep and is not locked into past work.

The problem is fragmentation: Notion for knowledge and planning, ChatGPT for learning, Anki for memory, VS Code for practice, GitHub and Velog for results. A tutor alone does not remove it. The product consolidates learning and turns one activity into several useful views without duplicate entries.

**The user thinks, explains, remembers and implements. The system records, classifies, schedules reviews, writes TIL drafts and publishes.**

| Tool role | Replacement in the app |
|---|---|
| Notion roadmap/notes | Knowledge + Roadmap + automatic linked notes |
| ChatGPT tutoring | Study with Native plan integration when verified, Bridge otherwise |
| Anki | Review with fixed cards and FSRS |
| VS Code | optional external editor; code/output recorded once; no IDE clone |
| GitHub | destination for generated learning Markdown and selected labs |
| Velog | generated title/tags/body; posting only after verified support |
| Interview prep | recall, interview and Project Deep Dive modes |

## Principles
- Learning actions stay human (reasoning, recall, explanation, writing learning code, diagnosis); administration is automated.
- Same record, many views. Original conversations are kept; summaries are searchable derivatives.
- Free study and external sources are first-class. Skipping a quiz, missing days or switching topics is never penalized.
- Distinguish studied, independently demonstrated and retained knowledge. Levels are evidence-based estimates, not hiring probabilities.
- Domain choice and curriculum are flexible; P0/P1/P2 are priorities, not gates.
- No extra paid inference. Existing ChatGPT history and memory do not transfer.
- Local-first; the user owns the data; public output excludes private evaluations, raw conversations and secrets.

## Success hypotheses (unmeasured, U-LEARN-01)
| Metric | Target |
|---|---|
| daily learning-management apps | one (Bridge and a code editor are exceptions) |
| duplicate input | zero in the normal flow |
| mandatory TIL writing | zero |
| management time | ideally ≤ 5 minutes/day, measured not enforced |
| clicks to start | 1–2 |
| recall | delayed independent answers at ~1 and ~7 days, with denominators |
| transfer | new scenarios and project-specific explanations |
| reliability | no fabricated practice claims, no unwanted publication |
| cost | no extra paid model charges; no automatic fallback |

The first useful session is the signal to start using the app, not the end of development. A successful tool makes studying easier even if nothing is ever published; GitHub/TIL is a requested convenience, not a measure of competence.

## Non-goals
Hiring tracker or ATS, IDE clone, social platform, gamified rankings, public SaaS, automatic solution generation as "study", compulsory article writing, automatic posting to unsupported services.
