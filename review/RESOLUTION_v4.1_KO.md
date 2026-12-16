# v4 검토 반영 결과 (v4.1)

> 비규범 문서다. `review/REVIEW_v4_KO.md`의 각 이슈를 어떻게 처리했는지와 v4 핵심 요구사항이 v4.1에 빠짐없이 남았는지를 기록한다. 구현 지시는 `docs/`만 따른다.
> 기준일 2026-12-16. 판정: **수용** / **부분 수용** / **미수용**.

## 1. 이슈별 반영

| 이슈 | 판정 | 반영 위치 | 비고 |
|---|---|---|---|
| C1 Offline/Bridge Study 미정의 | 수용 | `AI_TUTOR.md` §2 Provider 매트릭스, §2.1 Offline 모드별 동작, §7 Bridge, `UX_SPEC.md` R-UX-06/08 | 사용자 결정에 따라 Offline은 AI 결과를 만들지 않는다. 노트는 템플릿 생성기가 항상 동작한다(R-NOTE-03) |
| C1-2 Offline 자기평가 | 수용 | R-EVAL-06, R-AI-12, `evaluator_kind=self` | 모든 화면에 `self` 라벨 표시 |
| C1-3 SIWC 실패 판정과 실패 시 계획 | 부분 수용 | `INTEGRATIONS.md` §1.3 체크리스트, R-INT-05 | "N일 기한"은 두지 않았다(개발 시간 상한 없음 결정). 실패하면 Bridge 우선 UX를 유지하고, 문서나 계정이 바뀌면 재시도한다 |
| C2 턴 프로토콜과 구조화 출력 충돌 | 수용 | `AI_TUTOR.md` §1, §4 호출 계약, R-AI-01/02/06/07 | 턴은 순수 텍스트이고 펜스 proposal 블록도 쓰지 않는다. 평가와 생성은 비스트리밍 구조화 호출로 분리했다. 자동 재시도는 0회 |
| C2-3 노트·카드 후보를 세션 종료 때 모으기 | 수용 | §4 `summarize_session`/`propose_note`, 카드는 서버 규칙(R-LRN-10) | 모델은 카드 생성을 결정하지 않는다 |
| C3-a Phase 명칭 | 수용 | `REQUIREMENTS.md` §2 (A0/A1/B/C) | v4 Phase D 항목은 C의 MAY로 옮겼다. `check_spec.py`가 옛 표기를 거부한다 |
| C3-b 같은 기능이 다른 Phase에 배치됨 | 수용 | 기능표 §3, `DATA_MODEL.md` 테이블별 Phase | `sources`는 A0(시드 출처), 사용자 출처와 Intake는 A1, `artifacts`는 B. A1 Practice는 텍스트를 메시지와 attempt로 저장한다(R-PRAC-01) |
| C3-c A/C 기능의 단계별 범위 | 수용 | `REQUIREMENTS.md` §3 표의 A0/A1/B/C 열 | 31개 기능 모두 단계별 보장 범위를 적었다 |
| C3-d Phase A가 큼 | 수용 | A0/A1 분리, `IMPLEMENTATION_PLAN.md` §2 | A0 = Offline+Mock, learn/recall/free 모드 |
| C4-a Objective가 JSON 안에 있음 | 수용 | `concept_objectives`, `evaluation_objectives`, `question_objectives` | 전역 문자열 ID `<concept>.o.<slug>` |
| C4-b 카드 단위 모호 | 수용 | R-REV-01, `review_cards.question_key`, `content_version`/`row_version` 분리 | |
| C4-c 노트 단위 모호 | 수용 | `session_summaries`, `concept_note_revisions`, R-NOTE-01~06 | 사용자가 편집한 노트에는 새 생성분을 proposed 수정본으로 받는다 |
| C4-d session↔concept | 수용 | `session_concepts` (A0) | |
| C4-e turn 상태 테이블 | 수용 | `turn_requests` (A0), 재시도 = `attempt_no+1` | |
| C4-f ID 타입 충돌 | 부분 수용 | `DATA_MODEL.md` §2 | 사용자 결정에 따라 int PK와 key를 따로 두지 않고 커리큘럼 엔티티는 문자열 ID를 PK로 쓴다. 런타임 엔티티는 `<prefix>_<ULID>` |
| C4-g 회고 채점 | 미수용(대체) | R-STUDY-11 | 회고 채점은 하지 않는다. 평가가 필요하면 먼저 질문을 제시한다. 복잡도를 줄이기 위한 결정이다 |
| C4-g stale | 수용 | `derived_evidence.invalidated_at`, R-DATA-11 | 파생 방식으로 처리하고 문서 테이블에 stale 컬럼을 두지 않는다 |
| C4-g TIL current | 수용 | 최고 accepted revision, `STATES_AND_ENUMS.md` §8 | 노트·요약·TIL에 같은 규칙 적용 |
| C5-a 규칙 중복 | 수용 | `docs/INDEX.md` §1 담당 문서표 | 다른 문서는 ID로만 참조한다 |
| C5-b enum drift | 수용 | `STATES_AND_ENUMS.md` 단일화. timing, origin(message/attempt 분리), verification(`app_verified`는 예약값), TIL/발행 상태 분리, timezone 설정화 | `check_spec.py`가 DATA_MODEL의 enum 참조를 검사한다 |
| C5-c 우선순위 모호 | 수용 | `INDEX.md` §2, `AGENTS.md` Spec change policy | 충돌하면 해당 부분 작업을 멈추고 보고하며 문서는 수정하지 않는다 |
| C5-4 DECISIONS 격하 | 수용 | `DECISIONS.md` (informative, D-01~D-22) | v3 참조는 삭제했다 |
| M1 요구 강도 | 수용 | 모든 규범 문서에서 `**R-…** · MUST · Phase · F — ` 형식, 한 줄에 요구사항 하나 | 243개 요구사항 |
| M2 추적성 | 수용 | `ACCEPTANCE_TESTS.md` (Phase, Kind, Features, Requirements 열), §3 Exit 기준 | 모든 MUST가 같은 단계 이후의 테스트에 연결됐는지 스크립트로 검사 |
| M3 시드 산문 | 수용 | `seeds/curriculum.yaml`, `seeds/sources.yaml`, `seeds/concepts/*.yaml`, `CURRICULUM.md` §3 스키마 | 145개 개념, 상세 3개, 질문 13개 |
| M4 API 겹침과 빈 곳 | 수용 | `API.md`: `answer_to_question_id`, fork(`parent_session_id`), 카드 suspend, 세션 개념 링크, Git 설정 검증, intake preview/commit 분리, 삭제 대상 명시 | 개념 병합(alias merge)은 C(R-KNOW-04) |
| M5 복잡도 예산 | 수용 | idempotency 범위 enum, Host/Origin은 A0, CSRF 토큰은 A1 | |
| M6 AGENTS.md 실무 정보 | 수용 | `AGENTS.md` Repository layout / Commands / Pinned versions, `HARNESS.md` §2 명령 계약 | 실제 명령은 A0 1단계에서 에이전트가 실행해 본 뒤 기록한다 |
| m1 Review 라우팅 | 수용 | R-REV-09, `UX_SPEC.md` §5 | |
| m2 Settings 이중 소스 | 수용 | R-SET-01, `ARCHITECTURE.md` §6 | YAML 설정 파일 없음 |
| m3 L3 판정 | 수용 | `LEARNING_DESIGN.md` §4 | `user_submitted`/`app_verified`와 matched/accepted만 인정 |
| m4 Windows 특이사항 | 수용 | `ARCHITECTURE.md` §8, U-SQL-01, U-WIN-01 | |
| m5 문서 메타 | 수용 | 모든 docs 첫 줄의 `v4.1 · 날짜 · 상태 · Owns` | 스크립트로 검사 |
| m6 PRD 통합본 | 수용 | 통합본은 저장소에 두지 않음 | 생성 스크립트도 만들지 않았다(필요해지면 추가) |
| m7 README/START_HERE 중복 | 수용 | README = 저장소 안내, START_HERE = 비규범 한국어 요약 | |
| 부록 A core 테이블 | 부분 수용 | `DATA_MODEL.md` | `evaluations`를 append-only 테이블로 두고 corrections를 통합했다. `misconceptions`, `request_log`, `derived_evidence`를 추가했다. ID는 문자열 PK |
| 부록 B 착수 프롬프트 | 수용(개정) | `IMPLEMENTATION_PLAN.md` §7 | 결과, 검증, 자율 범위, 보고 형식 중심으로 짧게 작성했다 |

## 2. 추가 요청(하네스) 반영
| 요청 | 반영 위치 |
|---|---|
| ExecPlan과 진행 상태 관리 | `docs/PLANS.md`, `docs/exec-plans/{active,completed}/`, `tech-debt-tracker.md` |
| 일관된 설치·실행·시드·테스트 명령 | `HARNESS.md` §2 (`scripts/dev.py` 명령 계약), `AGENTS.md` Commands |
| Playwright 실제 UI 흐름 검증 | `HARNESS.md` §6, `e2e` 종류 테스트(AT-44 등) |
| 아키텍처·제품 원칙 자동 검증 | `HARNESS.md` §4 (지금 동작하는 `check_spec.py` + A0에서 작성할 아키텍처 테스트) |
| AI 튜터·평가 품질 데이터셋 | `evals/grading/cases.yaml`(16건), `evals/tutor/cases.yaml`(10건), `HARNESS.md` §5, R-AI-13 |
| 명확한 완료 기준 | `HARNESS.md` §8, `ACCEPTANCE_TESTS.md` §3 |
| 자율 구현 권한 | `HARNESS.md` §7, `AGENTS.md` Autonomy |
| 튜터 권한과 개발 에이전트 권한 구분 | `AI_TUTOR.md` §8(런타임 튜터) ↔ `HARNESS.md` §7(개발 에이전트) |
| 반복 문제는 프롬프트가 아니라 환경으로 해결 | `HARNESS.md` §1, §9, `AGENTS.md` |
| 불필요한 인프라 금지 | `HARNESS.md` §10, R-ARCH-02 |

참고한 자료: OpenAI "Harness engineering"(2026-02-11), Codex cookbook "Using PLANS.md for multi-hour problem solving"(보관 처리된 레시피), OpenAI Prompt engineering·Reasoning 가이드. "GPT-6.3 Astra 프롬프팅 가이드"라는 단독 공식 문서는 찾지 못해서 위 공식 가이드의 GPT-6.3 Astra 관련 부분(결과·검증 방법·자율 결정 범위 명시, 계획과 진행 추적)을 반영했다(U-OAI-01).

## 3. v4 핵심 요구사항 보존 점검
| v4 요구사항 | v4.1 위치 | 상태 |
|---|---|---|
| 하나의 SQLite 원본, 파생 뷰 | R-GEN-01, R-DATA-01 | 유지 |
| 자유 학습, 직접 설명, 건너뛰기, 과거 세션 재개/이어가기 | R-STUDY-03, R-STUDY-07, R-HIST-02 | 유지 |
| 튜터는 제안하고 서버가 검증·저장 | R-AI-01, R-AI-19 | 유지(강화: 턴 출력은 제안도 하지 않음) |
| 유료 API 자동 전환 금지, 공유 한도 주의 | R-GEN-04, R-INT-03, R-INT-04 | 유지 |
| 모델 호출 전 사용자 메시지 저장, 불완전 출력은 평가 불가 | R-STUDY-04, R-AI-10, R-UX-07 | 유지 |
| 고정 카드 + 사용자 FSRS 등급, 전이 문제 분리, 원본·정정 보존 | R-REV-01~08, R-EVAL-04, R-EVAL-08 | 유지 |
| 전용 저장소 Git CLI 발행, 비공개 확인, 강제 push 금지 | R-GIT-01~04, R-INT-06~08 | 유지 |
| 정직한 UI, 가짜 결과 금지 | R-GEN-05, R-UX-03 | 유지 |
| 마이그레이션, 결정적 테스트, 실제 연동 테스트 분리 | R-DATA-03, `HARNESS.md` §3, `real` 테스트 | 유지 |
| 6개 학습 모드 | R-STUDY-01, R-STUDY-02 | 유지(A0 3개, A1 나머지) |
| 진단 | R-STUDY-13 | 유지(A1) |
| 평가 필드(도움 여부·시점·유형·판정·근거·정정) | R-EVAL-02, `attempts`/`evaluations` | 유지 |
| Knowledge/History/Search/Progress/Roadmap | R-KNOW, R-HIST, R-SRCH, R-PROG, R-ROAD | 유지 |
| 통합 Intake, 출처 보존 | R-INTK-01~05 | 유지 |
| 전체 트랙 outline + 상세 시드 3개 | R-CUR-01, R-CUR-02, `seeds/` | 유지(데이터 파일화) |
| 세션 종료 시 자동 노트·복습 후보 | R-STUDY-08, R-NOTE-*, R-LRN-10 | 유지 |
| 날짜별 TIL, 수정본, 수동 편집 보존, 빈 TIL 금지 | R-TIL-01~06, R-LRN-18~21 | 유지(시간대 설정 가능) |
| 기본 로컬, 비공개 자동 push 옵트인, 공개는 수동, Velog 복사 | R-GIT-01, R-GIT-04, R-VEL-01 | 유지 |
| Labs, 프로젝트 딥다이브, 코딩테스트 | R-PRAC-*, R-PROJ-*, R-CODE-* | 유지 |
| 하루 마감(22:30, 수동, 놓친 날 처리) | R-TIL-04, R-INT-11 | 유지 |
| 숙련도 L0~L4 파생, 재검토 필요 표시 | `LEARNING_DESIGN.md` §4 | 유지(판정 규칙 구체화) |
| 출처 provenance 4종 | `source_provenance`, R-SRC-* | 유지 |
| 보안: loopback, Host/Origin, CSRF, 비밀 저장소 | R-SEC-01~06 | 유지 |
| Mock 분리 | R-GEN-06, R-DATA-06 | 유지 |
| 채점 스모크 10건, 8/10 기준 | `evals/grading`(16건), R-AI-13(80%, 허위 독립 승격 0) | 유지(확장) |
| 7일 개인 학습 평가 | `ACCEPTANCE_TESTS.md` §5 | 유지 |
| 주간 회고, 인적성 선택 체크리스트 | R-PROG-04, R-APT-01 | 유지(C) |
| v4 Phase D 선택 기능(Velog 자동 발행, 문서 RAG, 음성, 모바일 등) | R-EXT-01, R-VEL-02 (C, MAY) | 유지(사양 변경 후 구현) |
| 성공 지표, 비목표 | `PRODUCT.md` | 유지 |

**의도적으로 바꾼 것**(모두 사용자 결정이나 검토 반영에 따름): Bridge 턴 단위 입출력은 선택 사항에서 C의 MAY로 옮김(D-04), 회고 채점 제거(D-22), 모델의 카드·노트 후보 제안을 서버 규칙으로 대체(D-06), Review를 Study 모드에서 별도 화면으로 분리(D-18), YAML 설정을 SQLite로 대체(D-14), 개발 모델 이름(Astra/Sol 등) 언급을 명세에서 제외(모델 선택은 사용자 몫).

## 4. 남은 문제
- `evals/` 라벨은 초안이다. 사용자 검토 전에는 R-AI-13 판정에 쓰지 않는다(U-GRADE-01).
- 상세 시드의 기술 내용과 참고 링크 내용은 사람이 검토하지 않았다. 링크는 접속만 확인했다(U-SRC-01).
- Native 연동, 구조화 출력, 공유 한도, `gh` 비공개 확인, Velog 쓰기 API는 모두 미검증이다(`ASSUMPTIONS.md`).
- `scripts/dev.py`와 아키텍처 테스트는 A0 1단계에서 만든다. 지금 동작하는 검사는 `check_spec.py`뿐이다.
- 의미 수준의 문서 간 일관성은 스크립트로 검사할 수 없다. 독립 검토 결과와 그 처리는 이 파일 §5에 기록한다.

## 5. 독립 일관성 검토 반영 (2026-12-16)
`check_spec.py`가 통과한 뒤, 별도 에이전트가 문서 사이의 의미 충돌을 검토해 25건을 찾았다. 22건은 반영했고 3건은 남은 과제로 둔다.

| 구분 | 반영 내용 |
|---|---|
| 발행 상태 | `git committed→blocked`, `local_file pending→blocked` 전이를 추가했다. `blocked` 의미에서 `local_only`를 뺐다. `커밋`은 §2.3의 1~7단계를 실행하고 `committed`에서 멈춘다. `공개 발행`은 공개용 Markdown 내보내기로 정의하고, 비공개가 확인되지 않은 원격에는 push하지 않는다 |
| 평가 의미 | `unassessed` 의미를 R-AI-22에 맞췄다. 전체 판정에 '정답·부분정답 없이 오답이 있으면 `incorrect`' 규칙을 추가하고 검사 스크립트에도 반영했다. g10은 `incorrect`로 다시 라벨링했다. 평가셋 필드는 `independent_success`로 바꿨다 |
| 도움 판정 | 질문이 대기 중일 때 정답을 요청받으면 튜터는 `정답 보기`를 안내한다. 질문을 제시한 뒤 제출 전에 튜터 응답이 하나라도 오가면 그 답은 최소 `hint`로 판정한다. t04를 이에 맞게 수정했다 |
| 상태 전이 | `failed`/`declined` 상태에서도 자기평가로 `evaluated`가 될 수 있다. 사용자가 정지(suspend)한 카드는 다시 자동 생성하지 않는다. `card_eligible`은 false→true 변경만 허용한다 |
| 범위 정리 | 완료된 세션에서도 링크와 파생 문서는 편집할 수 있고, 완료된 세션으로 Bridge를 가져오면 이어지는 새 세션이 생긴다. Intake의 코드·출력·프로젝트 문서는 B부터 받는다. 평가 원문(raw output)은 A1부터 `ai_calls`에 저장한다 |
| 설정·게이트 | `model_verdicts_trusted` 설정을 추가했다(Native·Bridge 공통). 사용자가 확인하는 것은 판정이 같은 `correction`으로 기록한다. `검토 필요` 표시는 저장하지 않고 파생 규칙으로 계산한다. 모델이 제안한 학습 목표는 `propose_note` 출력에 담는다 |
| 기타 | B 단계 종료 기준에서 구현하지 않은 MAY 테스트는 제외한다. `POST /api/questions`(B)를 추가했다. AT-04에 전제 조건을 명시했다. API Tables 열을 일부 보완했다. Mock 실패 fixture는 모든 `provider_error` 값을 다룬다. C 단계 링크 검사 모듈을 외부 통신 예외로 허용했다. 하루 마감 재실행 규칙을 정리했다. UX 컨트롤(`다른 자료를 봤어요`, `커밋`)을 추가했다. 개발 에이전트가 사용자에게 먼저 물어야 하는 문서 범위를 INDEX §1 기준으로 통일했다. 계획 기본값 표에서 MUST 결정은 뺐다. 상세 시드의 오개념과 학습 목표 연결을 하나 고쳤다 |

**남은 과제(사용자 결정 또는 다음 시드 작업)**
- ~~`ml.training_inference.o.generalization` 분리~~ → 사용자 결정(2026-12-16)으로 해결: `o.loss_gradient`(손실·그래디언트·학습률)를 새로 만들고 `o.generalization`은 데이터 분리·일반화만 다룬다. 오개념 `m.bigger_lr_faster`와 카드 질문 `q.loss_gradient`를 추가했다. `q.compare`는 세 목표를 채점하며, 평가셋 g07/g08도 이에 맞췄다.
- ~~L4용 engineering 질문~~ → 사용자 결정(2026-12-16)으로 해결: 상세 시드마다 engineering 질문을 하나씩 추가했다(`cs.process_thread.q.worker_design`, `cs.async_concurrency.q.agent_tool_calls`, `ml.training_inference.q.overfit_diagnosis`). 모두 전이 문제(`transfer: true`, 카드 아님)라 Offline에서도 자기평가로 L4 근거를 남길 수 있다.
- Today, 개념 페이지, 세션 조회, Intake commit 행의 API Tables 열은 아직 완전하지 않다. A0 구현 중 ExecPlan에서 보완한다.
