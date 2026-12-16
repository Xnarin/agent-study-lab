# UX — one learning workspace

Desktop first, understated editor-like visual style (Notion/Linear), Korean UI. Light/dark optional; avoid decorative dashboards. Main content readable, keyboard navigation and visible focus; narrow screen reflows, but localhost-only does not imply phone access. No mandatory mobile service; secure LAN/export is optional later.

## Information architecture
```
Study Lab    [통합 검색 Ctrl+K]
WORKSPACE    Today / Study / Review / Interview
LIBRARY      Knowledge / History / Labs / TIL
INSIGHTS     Roadmap / Progress
RECENT       last 3 sessions
             Settings (connection + privacy)
```
Groups collapse; Review and Interview route to Study modes, Roadmap reuses concept data, History and Labs open original records. More views do not mean more inputs. On normal days only Today and Study are needed. Global search can open source or resume. Keyboard shortcut scoped to app, not text entry.

## Today
```
오늘의 학습   [25분] [50분] [90분]
[이어서 공부] (only if exists)   [자유 질문]
복습 예정 3개 · 약 10분          [복습 시작]
오늘의 신규 추천 1개
  Event Loop / 추천 이유 / 목표 / 예상 시간
  [학습 시작] [다른 주제]
최근 학습    어제: Process & Thread [열기]
오늘의 TIL   로컬 저장 중 / Git 상태   [미리보기] [오늘 마치기]
```
No need to enter tags, title, difficulty or goals daily. Resume available after refresh. Provider status honest; quota/connection notice suggests Bridge or Offline without hiding saved history.

## Study
```
Sidebar | Topic / mode / optional progress   [일시 중지] [학습 종료]
        | Conversation (main)              | Collapsible context
        | AI explanation, examples         | objectives/prerequisites
        | User response                    | prior relevant session
        | Feedback and next question       | sources, auto note, evidence
        | [질문 또는 답변] [+ 자료/코드]    |
        | [힌트] [정답 보기] [모드 변경]    |
```
Chat autosaves; read and code snippets easy to copy. Show streamed text only when provider supports; unfinished response marked incomplete and no score. Practice accepts code/output or selected file, no automatic execution. Interview uses same composer, optionally hides feedback until end. Review answer hidden until reveal; no rating applied without user action. Finishing returns to Today and saves automatically; note/edit/card review optional. No extra forms.

## Knowledge, History, and Search
- Knowledge list grouped by track; each concept page includes current concise note, sources, related/prerequisite concepts, actual answers and misconceptions, independent evidence + recent failures, fixed review cards, linked sessions, labs, TIL. Show update time and historical note revisions. Users can edit notes, choose canonical concept/merge aliases, correct grade, suspend card.
- History is ChatGPT-style dated sessions; filters mode/topic/date; original message order, attachments and evaluation preserved. Continue a paused session; completed session opens read-only with `이어서 새 세션` to fork context, preserving old history. No reclassifying past AI answers as learner answers.
- Unified search matches Korean and English titles/aliases, transcript, notes, source title/URL, labs and TIL. Group results by type; snippet + date + highlighted match and navigate to source. Search raw learner questions, not just titles. Phase A literal substring search is enough for a small local DB, B indexed if needed; short Korean words still return matches. Empty query shows recent items.
- Labs lists experiment status, hypothesis/expected/actual, user-reported vs app-verified. Read code and output in same panel, export selected evidence. Project Deep Dive can select a saved project and one artifact; never upload entire repo.
- TIL calendar/list with date, current Markdown, revision history, local/Git state, exclusions, copy Velog text; public actions explicitly initiated by user.
- Roadmap is same concept tree with priority and dependency hints. Do not force a graph UI. Progress reports counts with denominators (assessed/total, independent successes/attempts, delayed recall, recurring misconceptions), not generic percentages of mastery. Weekly report links supporting records and suggests next topics.

## Settings, import and errors
Small settings panel: time, timezone, study goal, model available list, ChatGPT connect/disconnect, Bridge, local log folder, private repo opt-in, close time, export/delete. Default KST and 22:30 close, configurable. Unknown repository visibility blocks automatic push. Offline notice, saved answer status and retry action are non-blocking. No app install beyond local workspace needed in normal use. Data export JSON+Markdown and DB snapshot with explicit scope; excludes credentials. Deletion warns about previously published remote copies.
