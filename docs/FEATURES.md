# Full feature inventory

A = initial learning slice; B = core record/publishing integration; C = deeper everyday use; D = optional extension. Phases order dependencies, not deadlines or feature deletion. Simple read-only screens in A can be expanded in C.

| ID | Feature | Phase | Acceptance summary |
|---|---|---|---|
| F01 | Roadmap | A | track, concept, stable ID, priority, prerequisite, source, search; editable |
| F02 | Today recommendation | A | due reviews, resume, one default new concept, reason, manual choice |
| F03 | Diagnostic | A | asks known topic first; unknown topic can start with example |
| F04 | Adaptive tutor | A | modes, one question at a time, direct answer allowed |
| F05 | Practice | A/C | prediction/text exercise first; structured experiment and selected files later |
| F06 | Assessment | A | rubric before answer, assistance/timing/type, evidence, override |
| F07 | Automatic notes | A | raw session retained, derived note, editable; no extra form |
| F08 | Adaptive review | A | fixed cards, hidden answer, explicit rating, FSRS |
| F09 | Resume | A | refresh/restart and failed provider recovery |
| F10 | Knowledge + Progress | A/C | simple linked concept views and evidence counts; expanded filters later |
| F11 | Interview | A/C | text Q&A first; timed mixed/project sessions, feedback and review later |
| F12 | Resource library + intake | A/C | unified input, link/excerpt/provenance; richer source inspection later |
| F13 | Lab evidence | B/C | hypothesis, submitted code/output, actual vs predicted, links |
| F14 | Weekly review | C | actual counts, recurring misconceptions, next priorities |
| F15 | Personal settings | A/C | YAML defaults, small connection/time controls; full UI later |
| F16 | Backup/export/correction | A/C | JSON+Markdown/SQLite backup, deletion propagation, versioned corrections |
| F17 | Optional expansion | D | PDF/RAG, voice, alerts, hiring mapping, secure mobile if justified |
| F18 | History | A | dated raw sessions, open, resume/fork, filter and search |
| F19 | Daily TIL | B | auto KST grouping, evidence-linked Markdown, version and exclusions |
| F20 | Git publishing | B | dedicated private repo, local git commit/push; explicit opt-in |
| F21 | Local artifact intake | B/C | chosen files/output only, no directory auto-upload; editor integration optional |
| F22 | Velog | B/D | auto title/tags/body, manual copy; auto-post only after separate verification |
| F23 | Daily close | B | end-day button and local scheduler/catch-up, no duplicate document |
| F24 | Providers | A parallel spike | official SIWC, session Bridge, Offline, Mock; no paid fallback |
| F25 | Bridge/external dialogue intake | A | one shared intake with F12; raw speaker provenance and validation |
| F26 | Delayed recall/transfer | A/C | fixed review vs mixed independent transfer; show counts separately |
| F27 | Coding test | B/C | external problem link/solution/failed test, concepts and review; no platform clone |
| F28 | Project Deep Dive | B/C | attach selected README/code, question and link gaps; no assumption of ownership |
| F29 | Unified search | A/B | concept, transcript, notes, then labs/TIL/source links; Korean short terms |
| F30 | Source correction | A/C | distinguish link/excerpt/verified, mark impacted cards/notes/TIL stale |

Merged features share a single input surface, not independent data entry flows. Review/Interview are shortcuts into Study. Roadmap and Knowledge use same concepts, History and TIL use same learning records. Do not introduce feature-specific mini-apps.
