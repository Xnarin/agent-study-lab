# Complete the local study workspace
Phase A1 · 2026-12-16 · completed with AT-25 exception on codex/impl-a1 from 278aadc

## Purpose / Big Picture
Extend the Offline loop with manual imports, editable evidence and discovery. Keep Native gated. See REQUIREMENTS §3 and IMPLEMENTATION_PLAN §3.

## Progress
- [x] 2026-12-16 12:25Z M1 AI 호출 기록과 민감정보 제거
- [x] 2026-12-16 12:29Z M2 Bridge·가져오기·출처
- [x] 2026-12-16 12:31Z M3 심층 탐구·실습·면접·진단
- [x] 2026-12-16 12:33Z M4 정정·삭제·노트 버전
- [x] 2026-12-16 12:37Z M5 개념·로드맵·진행도·검색
- [x] 2026-12-16 12:44Z M6 세션 토큰·제공자 설정
- [x] 2026-12-16 12:50Z M7 Mock 평가와 전체 검증

## Surprises & Discoveries
A0 archive flags and source edits can be overwritten by the seed loader. Check reload and restart.

## Decision Log
- 2026-12-16 Codex — AT-25 includes note deletion but API §2 defines only PATCH and accept/reject for notes. Keep immutable history, defer deletion and propose an explicit tombstone revision and DELETE route. R-SRC-02 and R-DATA-14 provide no seed-source tombstone. User-added sources delete permanently, deleted seed sources return on reload. Propose a seed exclusion flag. Card warnings derive from source/note changes without rewriting immutable questions.

2026-12-16 Codex — port 8877 was available. Preserve ASL_PORT. No real Native track (AT-40). A0 decisions about new card times and Mock cards remain unchanged.

## Outcomes & Retrospective
All seven milestones executed. 37 pytest and 11 Chromium tests passed. AT-25 covers corrections, search, invalidation and source deletion but cannot cover note deletion without an API decision. AT-40 is an independent track. Native eval not run: Native unavailable (U-NAT-01 through U-NAT-05). U-GRADE-01 is still open. U-SQL-01 is not required by the A1 substring search.

The A0 upgrade test preserves a learner message and checks foreign keys. UI inspection caught raw alias JSON, now rendered with separators. Commands dev and start were exercised with disposable databases on 8877. Inspected Today, Study, Bridge, Intake, History, concept page, Review, Roadmap, progress, search, library and settings. Mock fixtures include bad quotes, malformed output and overgrading. Objective agreement 11.11%, one false promotion, 96% quote validity, 12.5% invalid outputs. Tutor 5/10. No trust granted.

## Context and Orientation
Backend services use SQLite via Store. frontend/src/main.tsx owns hash navigation. Architecture checks compare contracts to docs/API and DATA_MODEL. No changes to normative files.

## Plan of Work
Follow M1–M7 in order. Update STATUS.md and commit with tests per step. Finish with check, test, e2e and both Mock evals.

## Concrete Steps
python scripts/dev.py migrate, seed, check, test, e2e. Run eval grading and eval tutor with --provider mock only.

## Validation and Acceptance
All automated A0 and A1 IDs in ACCEPTANCE_TESTS §2. Review screenshots and test migration with disposable data.

## Idempotence and Recovery
Use transactional migrations from a0, idempotent requests and payload deduplication. Do not reset learner data.

## Interfaces and Dependencies
API §2 through A1, existing pinned stack. Same editor layout, left navigation and inline evidence controls.

## Artifacts and Notes
- M1 AT-83 AT-09 AT-39 AT-59 — 호출 기록·오류·세션·아키텍처 테스트 통과
- M2 AT-19 AT-20 AT-21 AT-22 AT-73 — API·구조 10개와 Chromium 가져오기 통과
- M3 AT-03 AT-63 AT-64 — API 2개·세 문제 면접 Chromium 통과
- M4 AT-10 AT-25 AT-51 AT-70 — API·구조 11개·삭제 확인 창 통과. 노트 삭제 명세 보류
- M5 AT-24 AT-65 AT-66 AT-67 AT-68 AT-69 — 검색·시드·진행도·구조 12개와 Chromium 통과
- M6 AT-71 AT-75 AT-46 AT-56 — API·구조 12개와 Chromium 한도·재시작 통과
- M7 AT-61 AT-22 AT-24 AT-25 AT-65 AT-69 AT-76 — check, test, e2e and both Mock eval runners completed. See STATUS.md for results.
