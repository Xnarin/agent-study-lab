# Learning design

## Daily flow
Start with due reviews within the available time; resume or choose one recommended new topic. Additional topics are optional, not the default. A 25-minute session might contain 5 minutes recall, 15 minutes learning and 5 minutes explanation/application; 50 minutes permits an experiment. No strict timers or forced tests. On a short day, one question or only review is valid. On longer days add another CS/AI topic, not a compulsory track quota.

Recommendation is deterministic: active unfinished session, due active fixed cards (oldest overdue first, cap by time), then P0 concepts with repeated independent gaps or unmet prerequisites, then P1/P2 as requested. Show reason and allow override. A prerequisite is a suggestion, never a lock. Use available time, recent evidence and priority; do not treat unassessed as incorrect or recommend only weaknesses forever. No additional grading calls for recommendations.

## Different learning paths
| User state | Tutor sequence |
|---|---|
| Forgotten CS | one diagnostic → targeted correction → own explanation → later recall |
| New ML/LLM | goal + worked example → intuitive mechanism → simple reasoning → later retrieval |
| Previously used RAG/Agent | explain existing choices → compare alternatives → predict/measure failure |
| Python | predict output → run locally → compare and explain |
| Backend | reproduce failure → cause → trade-off and fix |
| Coding test | attempt before hint → inspect counterexample → independently explain complexity |
| Interview | one question → answer unaided → follow-up → feedback at end |
| Free question | answer directly; optionally offer verification; record as studied, not mastered |

Tutoring methods: active recall, spaced practice, self-explanation, worked examples with faded support, application to new scenarios. Do not confuse transfer of learning with ML transfer learning. Sources: Dunlosky et al. https://pubmed.ncbi.nlm.nih.gov/26173288/ ; retrieval practice review https://www.nature.com/articles/s44159-022-00089-1 ; spaced practice https://link.springer.com/article/10.1186/s41235-017-0087-y . These support general methods; no proof of this app's effectiveness yet.

## Evidence model
Separate question task type (`recall`, `explanation`, `application`, `engineering`) from timing (`immediate`, `delayed`, `unspecified`). A novel task can be tagged `transfer=true` even if immediate. Before asking, save versioned rubric with objective IDs, expected ideas and acceptable alternative wording, source refs and question text. Grade only targeted objectives. User answer must be preserved verbatim.

Per attempt record: assistance `none`, `hint`, `answer_seen` (visible source or answer supplied by AI also counts here; retain reason), origin `user`, `imported_user`, `ai`, `unknown`, verdict `correct/partial/incorrect/unassessed`, evidence quote/offset, correction, model/prompt/rubric version, source status. Imported or self-reported evidence is labeled and cannot automatically establish independent performance unless reliable transcript and assistance context are confirmed. User can correct a verdict or source; keep original.

| Display level | Derived rule (not saved as a mutable score) |
|---|---|
| L0 | no qualifying evidence; distinguish not assessed and incorrect |
| L1 | correct/partial with help, or partial unaided understanding |
| L2 | correct independent explanation covering required objectives |
| L3 | L2 plus correct independent novel application or credible user practice evidence (verification label retained) |
| L4 | L3 plus correct independent engineering comparison/trade-off/failure reasoning |

Use effective non-revoked evaluations; for multi-objective concept show coverage and evidence per objective, not a single unqualified number. If all required objectives do not meet a level, show partial coverage. Historical highest and latest relevant evidence may differ: latest independent failure shows `재검토 필요` without erasing earlier achievement. Delayed retention is separate: actual later independent answer results and FSRS due date. Do not use FSRS predicted probability as demonstrated memory. Do not count answer repetition, AI text or merely viewing a note as independent mastery. No probability/score invented from model confidence.

## Review contract
One stable question/rubric per card version. Create a card for important objectives after meaningful study or correction; existing active same objective+prompt version reused. User answer before reveal; show answer then actual rating Again/Hard/Good/Easy. Explain rating meanings; AI may give factual feedback but no automatic scheduler update. Persist actual rating, UTC timestamp, previous/next FSRS JSON, pinned library version. If a note correction changes answer expectation, suspend old card and create a new version; do not transfer history blindly. Transfer/mixed questions create attempts, not FSRS events. Model unavailable: fixed cards and self-rating still work. If scheduling fails, transaction rollback and retain due state plus attempted answer; do not silently switch algorithms.

## Notes and learning quality
At finish, derive short note: concept, why/how, limitation, user's independent explanation or lack thereof, correction, evidence-backed experiment, unresolved question, source. Include only relevant sections. A note can exist without assessment. Keep source provenance: `link_only`, `user_excerpt`, `verified_excerpt` (actual retrieval), `unverified_model`; mark conflicting facts and require review for affected cards. Corrections mark dependent cards/TIL stale; prior transcript remains as historical evidence unless user deletes it.

## Weekly and employment readiness
Suggested study mix: CS/Python + AI foundations + Agent/RAG/evaluation + backend practice; rotate based on actual weaknesses. Coding test P0, recommend regular independent problems (daily if feasible), not enforced. Project Deep Dive P0, practice why/alternative/actual result from selected projects even if excluded from final portfolio. Aptitude tests such as GSAT/SKCT only if target companies require them; keep an optional reminder/checklist, no separate engine. Weekly mixed independent questions and 1/7-day recall compare actual counts, include sample size; not an estimated interview pass rate. Application and resume scheduling stays outside app scope.
