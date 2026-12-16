# Record experiments and close a study day
Phase B · 2026-12-16 · active on codex/impl-b from 0f5aaeb

## Purpose / Big Picture
Link experiments to concepts and prepare a safe daily learning log from the local workspace (F13, F19–23, F27–28).

## Progress
- [x] 2026-12-16 13:07Z M1 실험·코딩·프로젝트·산출물 — AT-11 AT-42 AT-58 AT-82
- [x] 2026-12-16 13:10Z M2 TIL 작성·버전·Velog 초안 — AT-29 AT-30 AT-31 AT-32 AT-37
- [x] 2026-12-16 13:14Z M3 로컬 파일과 Git 발행 안전 검사 — AT-33 AT-34 AT-35 AT-54
- [ ] M4 하루 마감·누락 처리·통합 검색 — AT-36 AT-60

## Surprises & Discoveries
Multipart transfers bytes and a basename. A browser cannot attest whether a local file was reached via a symlink. Reject paths and link metadata, accept no server-side file references. A native picker would require a separately approved change for client-side symlink verification.

## Decision Log
- 2026-12-16 Codex — AT-41 is out of scope. Use temporary local repos with a simulated transport for remote updates. No push in this task. Keep A1 AT-25 decision unchanged.
- 2026-12-16 Codex — Keep the existing Malgun Gothic, #192f37 on white, #00695d actions and #eff5f4 panels. Use a left-aligned log with collapsible entries and evidence labels instead of a dashboard. Show the document and its revision decisions together.

- 2026-12-16 Codex — INTEGRATIONS §2.1 mentions a path pattern but ARCHITECTURE §6 rejects unknown settings and provides no pattern key. Use til/YYYY/MM/YYYY-MM-DD.md. Propose a validated path-pattern setting for customization. Store the expected URL as git_remote and resolve the matching remote name locally. For manual local edits keep the file and show a conflict diff. AT-35 and AT-54 simulate the transport via fetch inside temporary bare repositories. U-GIT-01/02 and U-VEL-01 remain unverified.

## Outcomes & Retrospective
Pending checks.

## Context and Orientation
See IMPLEMENTATION_PLAN §4, API, DATA_MODEL, LEARNING_DESIGN §§4–7 and INTEGRATIONS §§2–4. Reuse transaction, request_log and existing hash navigation.

## Plan of Work
Follow M1–4 above in sequence. Each ends with tests, STATUS.md and a local commit.

## Concrete Steps
Run focused pytest and Chromium tests per milestone. Finish with python scripts/dev.py check, test, e2e.

## Validation and Acceptance
Check all automated A0–B IDs. Inspect built screens using a disposable database and isolated Git fixtures.

## Idempotence and Recovery
Migrate A1 transactionally. Preserve originals, deduplicate TIL by input hash and reconcile unknown publication states before retry.

## Interfaces and Dependencies
B routes in backend/app/api, SQLite migration b, React components. Keep the pinned runtime.

## Artifacts and Notes
- Started with clean branch and A1 on port 8877.
- M1 AT-11 AT-42 AT-58 AT-82 — API·마이그레이션·구조 13개와 파일 첨부 Chromium 통과. 원본 링크 판별 한계는 계획에 기록
- M2 AT-29 AT-30 AT-31 AT-32 AT-37 — API·구조 9개, Chromium 태그 복사·Markdown 다운로드 통과
- M3 AT-33 AT-34 AT-35 AT-54 — 임시 저장소·TIL·구조 16개 통과. 실제 push 없이 전송 모의 처리
