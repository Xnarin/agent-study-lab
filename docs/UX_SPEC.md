# UX

> v4.1 · 2026-12-16 · Normative · Owns: navigation, screens, interaction flows, UI copy for states, accessibility rules.
> Visual style and component choices are the implementer's decision within these rules.

## 1. Principles
Desktop first, Korean UI. Visual direction is a calm observatory: deep navy ground, gold serif headings, thin lines; the only decoration that carries data is the concept constellation map (§6). No HUD costume or decorative dashboards; body text stays at readable contrast. On a normal day only Today, Study and Review are needed; every other screen is a view of the same records.

- **R-UX-01** · MUST · A0 · F02 — Keyboard navigation with visible focus, labeled controls (Playwright locates them by role and accessible name), readable contrast, layout that reflows on narrow windows. Localhost only; no phone access implied.
- **R-UX-02** · MUST · A0 · F24 — Provider and integration states are shown as observed (`오프라인`, `Bridge`, `연결됨(검증 완료)`, `미검증`, `모의(Mock)`); a Mock badge is always visible when Mock is active.
- **R-UX-03** · MUST · A0 · F02 — No control appears that does nothing; a feature of a later phase is either absent or shown disabled with the reason.

## 2. Navigation
```
Agent Study Lab
[통합 검색 Ctrl+K]   (A1)
[학습 이어가기]       (only if a resumable session exists)
학습   오늘 · 복습
기록   학습 기록 · 실습 기록(B) · TIL(B)
지식   개념 지도(A1) · 진행도(A1) · 자료 가져오기(A1)
최근   last 3 sessions
설정   (pinned to the bottom of the rail)
```
Study is entered from Today, the concept map or a concept page; interview mode is a mode of Study. `#library` and `#roadmap` open the same 개념 지도 screen. The search shortcut is ignored while typing in a text field.

## 3. Today
```
오늘의 학습   [25분] [50분] [90분]                    제공자: 오프라인 ⓘ
[이어서 공부: Process & Thread]        (only if a resumable session exists)
복습 예정 5개 · 약 10분                  [복습 시작]
오늘의 신규 추천 1개
  Event Loop · 추천 이유: 선행 개념 학습 완료 · 목표 2개 · 약 35분
  [학습 시작]  [다른 주제 고르기]  [자유 질문]
최근 학습   어제 · Process & Thread [열기]
오늘의 TIL (B)  로컬 저장됨 · Git: 비공개 확인 필요   [미리보기] [오늘 마치기]
```
- **R-UX-04** · MUST · A0 · F02 — `학습 시작` starts the session in one click (R-TODAY-02). `다른 주제 고르기` opens a searchable concept picker grouped by track with priority and detail level.

## 4. Study
```
Topic · mode [learn ▾] · 제공자 배지            [일시 중지] [학습 종료]
Conversation                               | Context (side panel; below on narrow windows)
 - reference / tutor / learner messages    |  objectives + evidence status
 - question card (pending)                 |  prior session summary
                                           |  sources (provenance), misconceptions*
[입력창]  [☑ 답변으로 제출]  [보내기]         |  * shown after an attempt in recall
                                           |  session tools: Bridge/자료, linked concepts, 세션 삭제
[이해도 확인] [힌트] [정답 보기] [다른 자료를 봤어요] [ChatGPT에서 공부 (A1)] [+ 자료/코드 (A1)]
```
- **R-UX-05** · MUST · A0 · F06 — While a question is pending, `답변으로 제출` is on by default; turning it off sends a normal message (e.g. a side question). Hint and reveal ask for no confirmation but are labeled `도움 받음` on the attempt afterwards.
- **R-UX-06** · MUST · A0 · F24 — Offline Study shows the notice from `AI_TUTOR.md` §2.1 once per session and never shows a typing indicator. After an Offline attempt it shows `평가 대기` with `자기평가` and `나중에` actions.
- **R-UX-07** · MUST · A0 · F09 — Streaming text appears only when the provider streams; an interrupted reply shows `응답이 중간에 끊겼습니다` with `다시 시도`; incomplete replies never show grades.
- **R-UX-08** · MUST · A1 · F25 — Bridge: `ChatGPT에서 공부` shows the packet with `복사`, short instructions, and a paste box that opens the Intake preview; `가져오고 학습 종료` is the primary action.
- **R-UX-09** · MUST · A0 · F07 — `학습 종료` saves immediately and returns to Today with a small toast linking to the summary; editing notes or reviewing cards afterwards is optional.

## 5. Review
- **R-UX-10** · MUST · A0 · F08 — One card at a time: question → answer box (`건너뛰기` allowed) → reveal expected answer and checklist → four rating buttons with short meanings (`다시`: 기억 못 함, `어려움`, `보통`, `쉬움`) → next. Keyboard: Enter submits, 1–4 rate. No rating is applied without a click or key press.

## 6. Knowledge, History, Search, Roadmap, Progress
- Knowledge concept page (A0 minimal → A1 full): level and per-objective coverage with evaluator labels, current note (revisions, stale badge), sources with provenance, misconceptions seen, attempts, cards, linked sessions; B adds labs and TIL dates.
- History: sessions grouped by local date; filters (A1) mode/concept/date; open shows original order with origin labels (`앱`, `Bridge 가져옴`, `모의`), assistance and evaluator labels; paused sessions `이어서`, completed sessions `이어서 새 세션`.
- **R-UX-11** · MUST · A1 · F29 — Search (Ctrl+K) shows grouped results (개념, 대화, 노트, 요약, 자료; B: 실습, TIL) with date and highlighted snippet; Enter opens the original; empty query shows recent items.
- 개념 지도 (A1; replaces the separate concept picker and Roadmap): a constellation map with one cell per track, one star per concept in study order (size = priority, brightness = level L0–L4, line = study order), then the searchable list grouped by track with priority, detail level, prerequisite hints, level and `{개념} 학습 시작`, then the edit forms (priority/aliases/archive, add concept). The map is a visual summary and not focusable; the list is the keyboard path. Search dims non-matching stars.
- Progress (A1): counts with denominators, assisted vs independent, delayed recall, recurring misconceptions; each number links to its records.

## 7. Labs, TIL, Settings (B)
- Labs: list by kind (실험/코딩테스트) with outcome or judge result and verification label (`사용자 보고`, `사용자 제출`); detail shows hypothesis/expected/actual and artifacts.
- TIL: calendar/list, current Markdown, revisions (proposed ones with diff and accept/reject), exclusions, publication state per channel, `Velog용 복사`/`다운로드`, `커밋` (in `local_only` mode), `공개 발행` only as an explicit action after preview.
- Settings: time budget, timezone, provider and Native connection (A1), close time, TIL folder, Git working copy/remote/branch/publish mode with `검증` (B), export/backup (C). Unknown repository visibility shows `자동 push 차단됨` with the reason.
- **R-UX-12** · MUST · A1 · F16 — Deletion asks for confirmation naming what is deleted and that remote copies (Git) are not removed.
