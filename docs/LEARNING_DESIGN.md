# Learning design

> v4.1 · 2026-12-16 · Normative · Owns: daily flow, recommendation algorithm, evidence and timing rules, mastery/retention derivation, review card rules (FSRS), note/summary content rules, TIL content rules, weekly review.
> Tunable defaults are marked *(default)*. Those with a key in `ARCHITECTURE.md` §6 are settings; the others change by a small edit of this document, with no redesign.

## 1. Daily flow
Open the app → due reviews or resume → one recommended new concept (more topics optional) → explain, ask, practice → finish → summary, note, cards and links created automatically → at day close a TIL is prepared. A short day with one review or one question is a valid day. No timers, no forced tests.

| Learner state | Tutor sequence |
|---|---|
| forgotten CS | one check question → targeted correction → own explanation → later recall |
| new ML/LLM | goal + worked example → mechanism → simple reasoning → later retrieval |
| used RAG/Agent before | explain past choices → compare alternatives → predict/measure failure |
| Python | predict output → run locally → compare and explain |
| Backend | reproduce failure → cause → trade-off and fix |
| Coding test | attempt before hint → counterexample → explain complexity independently |
| Interview | one question → unaided answer → follow-up → feedback at end |
| Free question | answer directly; offer a check; record as studied, not mastered |

Methods: retrieval practice, spacing, self-explanation, worked examples with fading support, application to new scenarios ("transfer of learning", not ML transfer learning). References support the general methods only; this app's effect is unmeasured (U-LEARN-01): Dunlosky et al. https://pubmed.ncbi.nlm.nih.gov/26173288/ ; retrieval practice https://www.nature.com/articles/s44159-022-00089-1 ; spacing https://link.springer.com/article/10.1186/s41235-017-0087-y .

## 2. Today recommendation
- **R-LRN-01** · MUST · A0 · F02 — Today is computed by these deterministic rules, without model calls:
  1. **Resume**: the most recently updated `active` or `paused` non-mock session, if any.
  2. **Due reviews**: active non-mock cards with `due_at ≤ now`, oldest first, capped at `max(1, floor(budget × 0.4 / 2))` cards *(default: 2 min/card, 40% of budget → 5/10/18 for 25/50/90)*.
  3. **One new concept**, first match wins:
     a. a P0 concept flagged `재검토 필요` (§4) with ≥ 2 independent non-correct attempts in different sessions;
     b. the first concept of `start_sequence` (in `seeds/curriculum.yaml`) not yet studied;
     c. the first not-yet-studied concept of effective priority P0 whose prerequisites are all studied, by track order then concept order;
     d. the same for P1, then P2.
     "Studied" = at least one completed non-mock session linked to the concept. Enabled tracks and non-archived concepts only.
  4. The reason string names the rule (e.g. `처음 시작 순서 2번째`, `선행 개념 학습 완료`, `최근 독립 답변 2회 부족`).
- **R-LRN-02** · MUST · A0 · F02 — Prerequisites only order suggestions. Choosing a concept with unstudied prerequisites shows a hint, never a block.
- **R-LRN-03** · MUST · A0 · F02 — `pending`/`unassessed` evidence is never treated as incorrect.

## 3. Evidence model
- **R-LRN-04** · MUST · A0 · F26 — Task type comes from the question (`task_type`, `transfer`). Timing is set by the server when the attempt is created:
  - review card answer → `delayed`;
  - question presented after at least one `assistant` message (`reference` or `chat`) on that concept in the same session → `immediate`;
  - question presented before any such message, and the concept was studied on an earlier local date → `delayed`;
  - otherwise → `unspecified`.
- **R-LRN-05** · MUST · A0 · F06 — Assistance is computed by the server for the pending question: any `reveal`, skip or full solution → `answer_seen`; else any `hint`, or any assistant turn completed between presentation and submission → `hint`; else `none`. Imported attempts start as `unknown`. The learner may add a disclosure (`다른 자료를 봤어요`) which upgrades assistance with a reason; assistance is never downgraded except in the import preview.
- **R-LRN-06** · MUST · A0 · F06 — Independent evidence = non-mock attempt, assistance `none`, effective verdict from any evaluator. The evaluator kind (`self`, `native_model`, `bridge_model`, `correction`) is shown next to every derived claim.

## 4. Mastery and retention (derived, never stored)
Per concept, over non-archived **required** objectives, using effective verdicts of non-mock attempts:

| Level | Rule |
|---|---|
| L0 | no attempt with verdict `correct`/`partial` on any objective |
| L1 | some `correct`/`partial` evidence, but L2 not met |
| L2 | every required objective has an independent `correct` verdict on an `explanation`, `application` or `engineering` question |
| L3 | L2 + an independent `correct` attempt on a `transfer` or `application` question of the concept, **or** a practice record linked to the concept with verification `user_submitted`/`app_verified` and outcome `matched` (lab) or `accepted` (coding); the evidence label is shown |
| L4 | L3 + an independent `correct` attempt on an `engineering` question of the concept |

- **R-LRN-07** · MUST · A0 · F10 — Show the highest level reached and per-objective coverage (`2/3 목표 독립 확인`). If the latest independent attempt on a required objective is `incorrect`/`partial` after the level was reached, show `재검토 필요` without lowering the historical level.
- **R-LRN-08** · MUST · A1 · F26 — Retention is shown separately: delayed independent attempt results (correct/total) and the next FSRS due date. FSRS predicted recall probability is never shown as demonstrated memory.
- **R-LRN-09** · MUST · A1 · F10 — A misconception is *recurring* when it appears in effective evaluations of ≥ 2 attempts in different sessions within 30 days *(default)*.

## 5. Review cards (FSRS)
- **R-LRN-10** · MUST · A0 · F08 — A card is created (if no `active` or `suspended` card exists for the `question_key`) when:
  a. an attempt is saved on a `card_eligible` question, or
  b. a session linked to the concept (`primary` or `question`) is finished and the concept has `review_default` questions.
  Card-eligible questions: seed questions marked `card`, template `q.explain`, user questions (`question_origin = user`). Generated questions become card-eligible only when the learner presses `복습 카드로 추가`.
- **R-LRN-11** · MUST · A0 · F08 — Review flow: question shown → learner types an answer or skips → expected answer and rubric checklist revealed → learner chooses again/hard/good/easy (meanings shown) → FSRS update in one transaction with `review_events` (prior/next state, pinned library version). The answer attempt is evaluated per `AI_TUTOR.md` §5 independently of the rating.
- **R-LRN-12** · MUST · A0 · F08 — The first due date of a new card is computed by FSRS from the creation time; cards of the same session are not all scheduled for the same minute *(implementation detail: rely on the library)*.
- **R-LRN-13** · MUST · A1 · F08 — If a note or source correction changes what a question expects, the question gets a new content version (R-REV-06); cards of affected questions show `검토 필요` until the learner confirms or edits (derived, not stored: the newest version of the card's question key is newer than the card's last review event).

## 6. Session summaries and concept notes
- **R-LRN-14** · MUST · A0 · F07 — Session summary (per session): topics, distinctions explained, the learner's own claims (quoted, attributed), attempts and effective verdicts with evaluator kind, corrected misconceptions, practice evidence (as labeled), unresolved questions, sources with provenance. AI explanation and learner statements are in separate sections.
- **R-LRN-15** · MUST · A0 · F07 — Template summary = the sections above filled from records (question prompts, verbatim answers, verdict labels, reference titles). It never paraphrases learner text into claims.
- **R-LRN-16** · MUST · A0 · F07 — Concept note (per concept, cumulative): what it is, why/how, limits, the learner's best independent explanation (quoted with date) or `아직 독립 설명 없음`, corrected misconceptions, practice evidence, open questions, sources. The template generator updates sections by appending dated entries from the new session and keeps earlier content; the model generator proposes a merged rewrite. Only relevant sections are shown.
- **R-LRN-17** · MUST · A0 · F07 — A note can exist without any assessment; its header shows the derived level, never a stored grade.

## 7. TIL content
- **R-LRN-18** · MUST · B · F19 — Eligible evidence for a local date: non-mock, non-excluded messages, attempts, evaluations, practice records and artifacts whose `created_at` falls on that date in the configured timezone. Cross-midnight sessions contribute to each date by event time.
- **R-LRN-19** · MUST · B · F19 — "Meaningful" = at least one learner message of ≥ 20 characters, an attempt, or a practice record *(default)*. Otherwise no TIL.
- **R-LRN-20** · MUST · B · F19 — TIL template:
  ```
  # YYYY-MM-DD TIL | <main concepts>
  ## 다룬 개념
  ## 헷갈렸던 부분과 교정
  ## 직접 적용한 내용   (only with practice evidence; verification label shown)
  ## 다음에 확인할 것
  ## 참고 자료          (provenance shown: 링크만 / 발췌 / 확인)
  ```
- **R-LRN-21** · MUST · B · F19 — A TIL never contains raw transcripts, ratings, evaluations, personal data, secrets, excluded records, numbers not present in evidence, or claims of running/reading what the evidence does not show. AI-written explanations are not presented as the learner's achievement. A pre-publish check enforces this (secret patterns, excluded IDs, transcript-length quotes) and blocks publishing on failure.

## 8. Weekly review and readiness (C)
- **R-LRN-22** · MUST · C · F14 — Weekly review shows actual counts with sample sizes (new concepts studied, independent successes/attempts, delayed recall results, recurring misconceptions, practice records) with links to records, and suggests next topics by §2 rules. No hiring-probability estimate.
- Suggested weekly mix: CS/Python + AI foundations + Agent/RAG/Evaluation + backend practice, rotated by actual weaknesses. Coding test (P0): regular independent problems recommended, not enforced. Project Deep Dive (P0): why/alternative/actual-result practice on chosen projects, even ones excluded from the final portfolio. Application scheduling stays outside the app.
