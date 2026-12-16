# Product definition

## User and problem
Single user: computer science student aiming for 2027 H1 hiring at Korean large enterprises, affiliates and mid-size companies; non-finance AI Agent Engineer, Applied AI and AI Backend. Industry remains open. Existing implementation experience does not guarantee independent explanation. Recent interviews exposed gaps in recall and technical reasoning. The user wants to choose which existing projects to keep, not be locked into past work.

The problem is fragmented workflows: Notion for knowledge/planning, ChatGPT for learning, Anki for memory, VS Code for practice, GitHub/Velog for results. A tutor alone does not remove fragmentation. The product consolidates learning and turns one activity into several useful views without asking for duplicate entries.

| Tool role | Replacement |
|---|---|
| Notion roadmap/notes | Knowledge + Roadmap + automatic linked notes |
| ChatGPT tutoring | Study with official plan integration, Bridge fallback |
| Anki | Review with fixed cards and FSRS |
| VS Code | Optional external editor; record code/output once, no IDE clone |
| GitHub | Destination for generated learning Markdown and selected labs |
| Velog | Generated title/tags/body; optional publication after verified support |
| Interview prep | Recall, interview and Project Deep Dive modes |

## Product principles
- Learning actions stay human: reasoning, recall, explanation, writing learning code, diagnosis. Administration is automated.
- Same record, multiple views. Original conversations are retained; summaries are searchable derivatives, not replacements.
- Free study and external sources are first-class. Do not penalize skipping a quiz, missed days or choosing a different topic.
- Distinguish studied, independently demonstrated and retained knowledge. Treat grades as evidence-based estimates, not objective hiring probabilities.
- Domain choice is not a gate. Preserve flexible P0/P1/P2 curriculum and project selection.
- Cost: no extra paid inference by default. Existing ChatGPT identity and memory do not automatically transfer.
- Local-first, user owns data; exported public content excludes private evaluations, original messages and secrets by default.

## Hypotheses and success metrics (not measured yet)
| Metric | Target |
|---|---|
| Daily learning management apps | one (Bridge fallback and code editor are exceptions) |
| Duplicate input | zero in normal flow |
| TIL writing | zero mandatory writing; optional editing/public review |
| Management time | ideally ≤5 minutes/day, measure rather than enforce |
| Start clicks | 1–2 |
| Recall | measure delayed independent responses at roughly 1 and 7 days, with denominators |
| Transfer | new scenarios and project-specific explanations |
| Reliability | no fabricated practice claims or unwanted publication |
| Cost | zero extra paid model charges when plan controls allow; no automatic fallback |

First useful session is the trigger to start using, not a requirement to finish all development. Reassess after seven days of use; this is evaluation, not a development freeze or cap. A successful tool makes studying easier even if no public article is ever written. GitHub/TIL remains a requested core convenience, not a measure of competence.

Non-goals: hiring tracker, full ATS, IDE clone, social platform, gamified rankings, public SaaS, automatic solution generation as study, compulsory article rewriting, automatic posting to unsupported services.
