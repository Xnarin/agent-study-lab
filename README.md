# Agent Study Lab v4 — 개발 기획 패키지

2026-12-16 · 개인용 학습 워크스페이스 · 구현 전 설계 기준

**공부는 사용자가, 기록·분류·복습 일정·TIL·발행은 시스템이.**

이 패키지는 v3와 사용자 피드백을 통합한 새 기준본이다. 개발 시간 상한이나 날짜별 개발 마감은 사용자 결정에 따라 두지 않는다. 제품 기능은 유지하고 구현 복잡도만 줄인다. 실제 학습은 앱 완성을 기다리지 않는다.

## 개발 시작
1. 프로젝트 루트에 이 패키지를 풀고 `AGENTS.md`를 읽힌다.
2. `docs/MVP_SPEC.md`의 첫 학습 흐름부터 구현한다. 구독 인증 검증과 브리지 기반 구현은 독립적으로 진행할 수 있다.
3. 단계별로 해당 상세 문서를 읽고 구현·테스트한다. 구현 완료, 모의 검증, 실제 연동 검증을 구분한다.
4. 최초 실제 학습 세션이 가능해지는 즉시 사용하고, 나머지 기능은 순서대로 붙인다.

| 문서 | 책임 |
|---|---|
| START_HERE_KO.md | 한국어 기획 요약 및 시작 가이드 |
| AGENTS.md | 개발 에이전트 지침 및 읽을 문서 |
| docs/MVP_SPEC.md | 초기 구현 계약 및 인수 기준 |
| docs/PRODUCT.md | 제품 목표, 사용자의 문제, 결정 사항 |
| docs/FEATURES.md | 전 기능 범위 및 단계 |
| docs/LEARNING_DESIGN.md | 학습·평가·복습·추천 규칙 |
| docs/CURRICULUM.md | 취업 준비 커리큘럼과 시작 후보 |
| docs/TUTOR_BEHAVIOR.md | 튜터 행동·구조화 출력·브리지 규격 |
| docs/UX_SPEC.md | 화면·내비게이션·사용 흐름 |
| docs/ARCHITECTURE.md | 기술 구조·API·오류 처리 |
| docs/DATA_MODEL.md | SQLite 스키마·원본·파생 데이터 |
| docs/INTEGRATIONS.md | ChatGPT·Git·Velog·로컬 마감 |
| docs/ACCEPTANCE_TESTS.md | 검증 시나리오와 학습 유용성 확인 |
| docs/IMPLEMENTATION_PLAN.md | 단계별 구현 계획, 착수 프롬프트 |
| docs/DECISIONS.md | 피드백별 수용 여부와 남은 검증 |

`MVP_SPEC`은 초기 개발 범위를 정의하고 상세 문서는 해당 책임 영역의 계약을 정의한다. 충돌하면 PRODUCT의 사용자 요구와 DECISIONS의 최신 결정에 맞게 문서를 함께 수정한다. v3의 PAT/REST 발행, Phase 0 선행 관문, 저장형 숙련도 필드, 일일 다중 신규 주제 기본값은 폐기한다.

이 문서들은 설계 산출물이며 앱 코드, 인증 정보, 실제 계정 연동 결과는 포함하지 않는다.
