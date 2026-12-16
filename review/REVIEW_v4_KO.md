# Agent Study Lab v4 — 구조 검토 (코딩 착수 전)

> v4.1에서 처리 완료. 이슈별 판정과 반영 위치는 [RESOLUTION_v4.1_KO.md](RESOLUTION_v4.1_KO.md)에 있다. 아래 링크의 줄 번호는 v4 기준이다.

> [!IMPORTANT]
> **이 문서는 명세가 아니다.** v4 설계 패키지를 코딩 에이전트에게 넘기기 전에 한 구조 검토 메모다.
> 여기에 적힌 제안은 `docs/`에 반영되기 전까지는 효력이 없다. 코딩 에이전트는 이 파일을 구현 지시로 해석하지 말 것.

- 검토 대상: `AGENTS.md`, `README.md`, `START_HERE_KO.md`, `docs/*.md` 13개 (v4, 2026-12-16)
- `agent_study_lab_PRD_v4.md`(통합본)는 `docs/` 13개 파일을 그대로 이어 붙인 것과 **줄 단위로 100% 일치**함을 확인했다. 그래서 레포에는 넣지 않았다(아래 m6 참고).
- 심각도: 🔴 착수 전에 반드시 수정 · 🟡 Phase A 진행 중 수정 가능 · 🟢 정리 차원

---

## 0. 요약 — 에이전트에게 넘기기 전에 고칠 5가지

| # | 문제 | 왜 위험한가 |
|---|---|---|
| C1 | **SIWC가 없으면 Study 화면이 실제로 어떻게 동작하는지 정의돼 있지 않다** | 제품의 중심인 튜터 대화, 질문 생성, 채점, 노트 요약이 모두 미검증 SIWC에 달려 있다. "gate가 아니다"라고 써 놨지만 실제로는 gate다. |
| C2 | **턴 프로토콜(JSON 1회 호출 + 스트리밍)이 연동 문서의 "structured output 가정 금지"와 충돌한다** | 가장 먼저 구현하는 핵심 경로가 provider 제약 때문에 막힐 수 있다. |
| C3 | **Phase 경계가 문서마다 다르다** (1A/1B와 A/B, A/C 기능, 테이블 phase) | 에이전트가 범위를 제멋대로 정하게 된다. Phase A가 "첫 슬라이스"치고 너무 크다. |
| C4 | **핵심 엔티티의 정체성이 불명확하다** (objective, card, note, session↔concept, turn, ID 타입) | 마이그레이션 뒤에 바꾸기 가장 비싼 부분이다. |
| C5 | **기준 문서(SSOT)와 우선순위 규칙이 없고 enum이 문서마다 다르다** | 같은 규칙이 4~5곳에 조금씩 다르게 적혀 있어, 에이전트가 아무거나 골라 구현한다. |

---

## 🔴 C1. Offline/Bridge 상태의 Study가 정의되지 않음

**현상**
- Provider는 SIWC(미검증) / Bridge / Offline / Mock 네 가지다 ([ARCHITECTURE.md#L17](../docs/ARCHITECTURE.md#L17)).
  - Offline = "static seeds and existing cards", 즉 응답을 생성하는 주체가 없다.
  - Bridge = 공부는 ChatGPT 웹에서 하고 결과를 한 번 가져온다. 앱 안의 대화는 없다.
  - Mock = 테스트 전용.
- 그런데 Phase A 요구사항은 앱 안에서의 적응형 튜터 대화를 전제로 한다: Learn/Recall/Deep Dive/Practice/Interview/Free 6개 모드, 진단(F03), typed turn proposal, 채점 제안, 세션 종료 시 자동 노트 ([MVP_SPEC.md#L8-L15](../docs/MVP_SPEC.md#L8-L15)).
- 자동 노트에는 모델이 없을 때의 대안이 없다. "Incomplete summary stays pending"이라서 Offline으로만 쓰면 노트가 **계속 pending 상태로 남는다**. TIL에는 템플릿 대안이 있는데 노트에는 없다.

**결과**: SIWC가 실패하면 Phase A는 "고정 카드 + 수동 import" 앱이 된다. 문서는 이걸 "genuine fallback"이라고 부르지만, 그 상태에서 화면이 어떻게 보이고 어떻게 동작하는지는 정의돼 있지 않다.

**제안**
1. MVP_SPEC에 **"Provider별 Study 동작 매트릭스"**를 추가한다.

   | 기능 | SIWC | Bridge | Offline |
   |---|---|---|---|
   | 튜터 응답 | 앱 내 스트리밍 | 없음 (패킷 복사 → import) | 없음 |
   | 질문 제시 | 생성 + 시드 | 시드 고정 질문만 패킷에 포함 | 시드 고정 질문만 |
   | 채점 | AI 제안 + 사용자 확정 | import한 attempt 후보는 unassessed, 사용자 자기평가 가능 | **루브릭 체크리스트로 사용자 자기평가** |
   | 세션 노트 | 모델 요약 | import한 summary(출처: imported) | **결정적 템플릿 노트** (질문/답변/루브릭 항목 나열) |

2. Offline 채점 = "루브릭 항목을 보여 주고 사용자가 체크"로 명시한다. 이렇게 하면 모델이 없어도 evidence 모델(assisted/independent)이 동작한다. 자기평가 결과는 `origin=self_assessed`처럼 따로 표시한다.
3. SIWC 스파이크의 **실패 판정 기준과 실패 시 계획**을 명시한다. 예: "N일 안에 checklist 1~4를 통과하지 못하면 Bridge를 기본값으로 두고 UX를 Bridge 중심으로 조정한다."

---

## 🔴 C2. 턴 프로토콜이 provider 제약과 충돌

**현상**
- TUTOR_BEHAVIOR는 한 번의 호출로 `reply + question + evaluation + note_candidates + review_candidates`를 담은 JSON을 받는다 ([TUTOR_BEHAVIOR.md#L27-L50](../docs/TUTOR_BEHAVIOR.md#L27-L50)). 동시에 "one model call preferred"다.
- ARCHITECTURE는 SSE 스트리밍을 선호한다 ([ARCHITECTURE.md#L17](../docs/ARCHITECTURE.md#L17)).
- INTEGRATIONS는 **"do not assume … structured output"**이라고 한다 ([INTEGRATIONS.md#L13](../docs/INTEGRATIONS.md#L13)).

세 문서를 동시에 만족하려면 "structured output이 보장되지 않는 모델에서 JSON 안의 `reply` 필드를 스트리밍으로 부분 파싱하며 표시하는" 구현이 필요하다. 깨지기 쉽고, 첫 슬라이스에서 할 일이 아니다.

**제안 — 응답 생성과 채점을 분리**
1. **Turn 호출**: 자연어 응답을 스트리밍한다. 끝에 선택적으로 펜스 블록(` ```proposal {json} ``` `) 또는 구분자 뒤 JSON을 붙여 `action`과 `question` 제안을 전달한다. 파싱에 실패해도 응답은 "ungraded"로 표시하면 된다.
2. **Evaluate 호출**: 저장된 question에 attempt가 생겼을 때만 별도로, 스트리밍 없이 호출한다. 입력은 저장된 루브릭과 사용자 답변이고 출력은 objective별 verdict와 인용이다. 이미 `attempts.evaluator_model/prompt_version` 필드가 있으므로 이 구조가 감사(audit)에도 더 자연스럽다.
3. 노트 후보와 카드 후보는 턴마다 받지 말고 **세션 종료 시 summarize 호출 하나**로 모은다.

이렇게 하면 "턴당 1콜" 원칙은 일반 대화에서 지켜지고, 채점이 있는 턴만 2콜이 된다.

---

## 🔴 C3. Phase 경계 불일치와 너무 큰 Phase A

### C3-a. 명칭과 매핑
- MVP_SPEC은 `Phase 1A / 1B`, FEATURES·IMPLEMENTATION_PLAN·DATA_MODEL·START_HERE는 `Phase A/B/C/D`를 쓴다. 1A=A, 1B=B라는 매핑은 어디에도 적혀 있지 않다.

### C3-b. 같은 기능을 다른 Phase에 배치
| 항목 | MVP_SPEC | 다른 문서 |
|---|---|---|
| code/output intake | **1A** ([MVP_SPEC.md#L13](../docs/MVP_SPEC.md#L13)) | IMPLEMENTATION_PLAN **Phase B 1번** ([IMPLEMENTATION_PLAN.md#L16](../docs/IMPLEMENTATION_PLAN.md#L16)), F21 **B/C** |
| `sources` 테이블 | 1A 시드에 source 필수, intake에 link provenance 필수, A21 테스트(link_only) | DATA_MODEL에서 **Phase B/C 테이블** ([DATA_MODEL.md#L20-L23](../docs/DATA_MODEL.md#L20-L23)) |
| `artifacts` 테이블 | 1A Practice 모드가 "code/output or selected file"을 받음 ([UX_SPEC.md#L39](../docs/UX_SPEC.md#L39)) | **Phase B/C 테이블** |
| Source correction | F30 **A/C** | `sources` 테이블이 B/C라서 A에서는 구현할 수 없음 |

### C3-c. "A/C" 기능의 A 범위가 정의되지 않음
F05, F10, F11, F12, F15, F16, F26, F30이 모두 `A/C`인데, Acceptance summary에는 A에서 무엇까지 하는지가 나뉘어 있지 않다. 그래서 에이전트가 A의 경계를 직접 정하게 된다.

### C3-d. Phase A가 "첫 사용 가능한 슬라이스"치고 크다
Phase A에는 6개 모드, 진단, Bridge, Offline, Mock, 루브릭 검증, 채점 정정, FSRS, 자동 노트, Knowledge, History, Search, Progress, Roadmap, 통합 Intake가 다 들어 있고, SIWC 스파이크도 병렬로 돈다. 그런데 AGENTS.md가 말하는 슬라이스는 `Today → Study → saved answer → note → review → History`로 훨씬 작다. **두 정의가 다르다.**

**제안**
1. 명칭을 `Phase A0 / A1 / B / C / D`로 통일하고 MVP_SPEC에서 1A/1B를 없앤다.
2. **A0 (walking skeleton, 며칠 안에 사용 가능)**: 시드 3개 + Today + Study(Offline 고정 질문, 자기평가) + attempt 저장 + 결정적 노트 + FSRS 리뷰 + History 읽기 전용. 모드는 Learn/Recall 2개, provider는 Offline/Mock만.
3. **A1**: Bridge, 나머지 모드, 진단, Knowledge, Search, Progress, Roadmap, Intake(+ `sources` 최소 버전).
4. `sources`는 **A1 core로 올린다**. `artifacts`는 Practice가 텍스트 입력만 받는 동안 B에 두되, MVP_SPEC 1A의 "code/output" 문구는 "텍스트로 붙여 넣은 code/output은 message로 저장"으로 고친다.
5. `A/C` 기능마다 **A에서 할 것 한 줄 / C에서 할 것 한 줄**을 FEATURES 표에 컬럼으로 추가한다.

> 참고: 개발 시간 상한을 두지 않는 것은 사용자 결정이므로 존중한다. 다만 2027 상반기 공채 일정을 보면 학습 시작까지의 리드타임이 짧기 때문에, A0를 따로 떼는 것이 그 결정과 충돌하지 않으면서 효과가 크다.

---

## 🔴 C4. 데이터 모델의 정체성(identity) 문제

마이그레이션 뒤에는 바꾸기 가장 비싼 부분이라 착수 전에 확정해야 한다.

### C4-a. Objective가 JSON 안에 있는데 조인 키로 쓰인다
- `concepts.objectives_json`([DATA_MODEL.md#L8](../docs/DATA_MODEL.md#L8))에 objective가 들어 있는데, 이 값을 `questions.objective_ids_json`, `attempts.objective_results_json`, `review_cards.objective_key`가 참조하고, Progress는 "objective별 커버리지"를 계산한다.
- objective ID는 `p1`, `a1`, `m1`처럼 **concept 안에서만 유일한 키**다. JSON이라 FK도 걸 수 없다.
- **제안**: `concept_objectives(id, concept_id, key, description, required, archived)` 테이블을 두고 `unique(concept_id, key)`를 건다. objective별 결과는 `attempt_objective_results(attempt_id, objective_id, ai_verdict, effective_verdict, quote, offsets)`로 정규화한다. 숙련도 계산 쿼리가 전부 이 테이블을 타기 때문이다.

### C4-b. 리뷰 카드의 단위가 모호하다
- "one active card per objective+fixed question key"인데, 시드의 고정 질문 하나가 objective 2개(p1, p2)를 다룬다. 그러면 **같은 질문으로 카드가 2장** 생기고, 사용자는 같은 질문에 두 번 답하고 두 번 평가해야 한다.
- 버전 관련 필드도 `questions.rubric_version`, `questions.fixed_card_key`, `review_cards.version`, `review_cards.version_counter`([DATA_MODEL.md#L14](../docs/DATA_MODEL.md#L14))로 4개나 된다. 내용 버전인지 낙관적 락인지 이름만 보고는 구분할 수 없다.
- **제안**: **카드 = 고정 질문 1개(의 버전)**로 정한다. objective는 루브릭 수준의 채점 단위로만 쓰고 스케줄링 단위로는 쓰지 않는다. 필드는 `card_key`(질문 계열), `content_version`, `row_version`(락)으로 이름을 분리한다.

### C4-c. Note가 세션 단위인지 개념 단위인지 불명확하다
- DATA_MODEL: `study_notes`에 `unique(session, revision)`가 있고 concept_id는 nullable이다. 세션 노트로 읽힌다.
- UX: Knowledge 개념 페이지에 "current concise note + historical note revisions"가 있고 사용자가 편집할 수 있다. 개념 노트로 읽힌다.
- 세션 하나가 여러 개념을 다루면 어느 노트가 개념의 "current"인지 정할 규칙이 없다.
- **제안**: 두 종류로 나눈다. ① `session_summaries`(세션 종료 시 파생, 원본 참조, 거의 불변) ② `concept_notes`(개념별 누적, 사용자 편집 가능, revision 관리, 세션 요약에서 "제안 diff"를 받음).

### C4-d. Session↔Concept 연결이 선택 사항으로 남아 있다
- "derived … or explicit link table when necessary"([DATA_MODEL.md#L18](../docs/DATA_MODEL.md#L18)). 그런데 History의 주제 필터, Knowledge의 연결 세션, Free Study의 "link relevant concept silently", TIL 그룹핑이 모두 이 연결을 필요로 한다.
- **제안**: `session_concepts(session_id, concept_id, link_source: primary|question|tutor_suggested|user, created_at)`를 core에 넣는다.

### C4-e. Turn 상태 테이블이 선택 사항이다
- "Model turn state can live on messages or small `turn_requests` table if needed"([DATA_MODEL.md#L29](../docs/DATA_MODEL.md#L29)). 그런데 이 시스템에서 가장 어려운 부분이 턴 처리다: 스트리밍, 중복 요청, 재연결, 프로세스 사망, 명시적 재시도.
- `unique(session, request_id, role)` 제약 아래에서 "재시도 = 원 입력에 연결된 새 모델 시도"를 어디에 저장할지도 정의돼 있지 않다. 같은 request_id로 assistant 메시지를 하나 더 만들면 제약을 위반한다.
- **제안**: `turn_requests(id, session_id, request_id unique, user_message_id, attempt_no, status: pending|streaming|completed|failed|interrupted, provider, model, error_code, assistant_message_id, started_at, finished_at)`를 **필수 core 테이블**로 둔다. 재시도는 같은 user_message_id에 `attempt_no+1`로 기록한다.

### C4-f. ID 타입이 충돌한다
- DATA_MODEL은 "integer or UUID stable IDs"([DATA_MODEL.md#L3](../docs/DATA_MODEL.md#L3))인데, CURRICULUM은 `cs.process_thread` 같은 문자열 slug를 `id`로 쓴다.
- **제안**: 내부 PK(int)와 `key`(slug, unique, 불변)를 분리한다. 시드와 API 경로는 key를 쓴다.

### C4-g. 그 밖의 스키마 공백
- **회고(retrospective) 질문**: 자유 대화를 나중에 채점하려면 "retrospective로 표시"해야 하는데([TUTOR_BEHAVIOR.md#L48](../docs/TUTOR_BEHAVIOR.md#L48)) `questions`에 그 플래그가 없다. `attempts.question_id`가 필수라 Interview 답변이나 Bridge import 답변도 질문 행이 있어야 한다.
- **stale/invalidated 상태**: 삭제나 정정이 "cards/notes/TIL을 stale로 표시"한다고 하는데 stale을 담을 컬럼이나 계산 규칙이 없다. 해결책은 두 가지다. `input_hash`를 다시 계산해 비교하는 파생 방식으로 할지, `stale_at` 컬럼을 둘지 정한다.
- **TIL의 current 선택**: "max accepted revision **or** explicit current flag"([DATA_MODEL.md#L26](../docs/DATA_MODEL.md#L26)). 둘 중 하나로 정한다.

---

## 🔴 C5. 기준 문서(SSOT) 부재, 우선순위 규칙 모호, enum 불일치

### C5-a. 같은 규칙이 여러 곳에 중복돼 있다
| 규칙 | 등장 위치 |
|---|---|
| FSRS / 고정 카드 | AGENTS #6, MVP_SPEC, LEARNING_DESIGN Review contract, DATA_MODEL invariants, ACCEPTANCE A07/A15~A17 |
| Git 발행 안전 | AGENTS #7, MVP_SPEC 1B, ARCHITECTURE Security, INTEGRATIONS B, ACCEPTANCE A33~A35 |
| Bridge | MVP_SPEC, TUTOR_BEHAVIOR, INTEGRATIONS A, DECISIONS |
| TIL 규칙 | MVP_SPEC, DATA_MODEL invariants, INTEGRATIONS B, UX |

중복될 때마다 표현이 조금씩 바뀌고, 이미 아래와 같은 drift가 생겼다.

### C5-b. Enum drift (확인된 것)
| 개념 | 문서 A | 문서 B |
|---|---|---|
| timing | MVP_SPEC: `immediate/delayed` | LEARNING_DESIGN: `immediate/delayed/unspecified` |
| origin | LEARNING_DESIGN(attempt): `user/imported_user/ai/unknown` | DATA_MODEL(message): `native/bridge/import/mock`. attempt의 origin 값은 정의되지 않음 |
| artifact 검증 | DATA_MODEL: `…/app_verified/…` | UX/MVP: **앱은 코드를 실행하지 않음**(sandbox 범위 밖). 따라서 `app_verified`가 될 수 있는 경로가 없다 |
| TIL 상태 | INTEGRATIONS: `local_saved/commit_ready/committed/pushed/blocked/conflict/unknown` + `템플릿 초안` | `daily_tils.status`와 `publication_state.status` 중 어느 enum이 어디 속하는지 정의되지 않음 |
| 날짜 기준 | 여러 곳에 "KST"가 고정으로 적혀 있음 | UX Settings에서는 timezone을 설정할 수 있음([UX_SPEC.md#L50](../docs/UX_SPEC.md#L50)) |

### C5-c. 우선순위 규칙이 모호하다
- README: "충돌하면 PRODUCT와 DECISIONS에 맞게 **문서를 함께 수정**한다." 코딩 에이전트가 이걸 읽으면 스펙을 직접 고쳐도 된다고 해석할 수 있다.
- DECISIONS는 v3 대비 변경 로그(changelog)와 현행 규범이 섞여 있다. 그리고 패키지에 없는 v3를 참조한다("v3 PAT/REST", "Phase 0", "726 lines").

**제안**
1. **우선순위를 명시**한다: `DATA_MODEL/ARCHITECTURE(계약) > MVP_SPEC(범위) > 상세 문서 > PRODUCT(의도)`. 그리고 "충돌을 발견하면 **구현을 멈추고 보고**하며 문서를 임의로 수정하지 않는다"를 AGENTS.md에 넣는다.
2. 규칙마다 **소유 문서를 하나** 정하고, 다른 문서에서는 한 줄 요약과 링크만 둔다. 예: FSRS는 LEARNING_DESIGN, Git은 INTEGRATIONS.
3. DATA_MODEL에 **`## Enumerations` 섹션**을 만들어 모든 enum을 한곳에 둔다. Pydantic/SQLAlchemy Enum이 이 섹션에서 바로 나오도록.
4. DECISIONS의 내용은 각 소유 문서에 반영하고, DECISIONS는 ADR 로그(참고용, 규범 아님)로 격하한다. v3 참조는 지운다.

---

## 🟡 M1. 요구사항 강도가 구분되지 않는다
- "prefer", "if needed", "when appropriate", "as needed", "optional", "may"가 규범 문장과 섞여 있다. 에이전트 입장에서는 무엇이 필수인지 알 수 없다.
- 문장이 전보체로 압축돼 있다("Recheck each run; never presume remote is private."). 한 줄이 최대 1,054자다(ACCEPTANCE_TESTS). diff, 리뷰, 부분 인용이 모두 어렵다.
- **제안**: 핵심 계약 문서(MVP_SPEC, DATA_MODEL, ARCHITECTURE, TUTOR_BEHAVIOR)는 `MUST / SHOULD / MAY`와 요구사항 ID(`R-REV-01` 등)를 붙인 bullet로 바꾸고, 한 줄에 한 요구사항만 둔다.

## 🟡 M2. 추적성(traceability)과 Phase 완료 기준이 없다
- 기능 F01~F30, MVP Acceptance 1~5, 테스트 A01~A44가 서로 연결돼 있지 않다.
- IMPLEMENTATION_PLAN의 Phase A 완료 조건이 "Prove full loop via **test A44 subset**"([IMPLEMENTATION_PLAN.md#L12](../docs/IMPLEMENTATION_PLAN.md#L12))인데, 그 subset이 무엇인지 정의돼 있지 않다.
- **제안**: ACCEPTANCE_TESTS 표에 `Phase`와 `Feature` 컬럼을 추가한다. 각 Phase의 **Exit criteria = 테스트 ID 목록**으로 정의한다(예: A0 = A01, A02, A04, A06, A12, A14, A15, A16, A23 + MVP Acceptance 1).

## 🟡 M3. 시드와 커리큘럼이 산문으로만 있다
- 상세 시드 3개가 CURRICULUM.md의 bullet 산문으로 적혀 있다. 에이전트가 이걸 손으로 옮기다가 내용을 지어낼 위험이 크다.
- 전체 outline 표의 셀은 "arrays/hash/stack/queue/tree/graph"처럼 개념이 묶여 있고 **stable ID가 없다**. ID는 "stable"이어야 하는데 에이전트가 임의로 만들게 된다.
- **제안**: `seeds/curriculum.v1.yaml`(outline 전체, 개념별 key, 선행 관계)과 `seeds/concepts/*.yaml`(상세 3개: objectives, 고정 질문, 루브릭, 오개념, 예제, 출처)를 **착수 전에 데이터 파일로** 만든다. 스키마는 CURRICULUM의 Seed contract를 그대로 쓰면 된다.

## 🟡 M4. API의 겹침과 빈 곳
- **Turn과 Attempt의 경계**: Study 입력창에 답을 쓰면 `/turns`로 간다. 그 메시지가 언제 pending question의 attempt가 되는지(사이에 힌트를 받았으면 assistance는 무엇인지) 규칙이 없다. 제안: "pending question이 있고 사용자가 '답변' 의도로 보낸 첫 메시지 = attempt. 의도는 UI 토글이나 버튼으로 받는다."
- **누락된 엔드포인트**: History fork(`이어서 새 세션`, POST /sessions에 parent_session_id를 넘기는지?), 카드 suspend, 개념 alias와 병합, session↔concept 링크 편집, Git 저장소 설정, intake preview/commit 분리(지금은 POST 하나에 "preview then commit"이라고만 적혀 있음).
- **모호한 엔드포인트**: `DELETE /api/{resource}/{id}`(어떤 리소스가 삭제 가능한지, 무엇이 연쇄 무효화되는지), `/api/auth/chatgpt/...`(placeholder).

## 🟡 M5. 복잡도 예산이 우선순위 없이 모두 같은 무게다
- 1인 로컬 앱에 낙관적 버전 컬럼, 모든 POST의 request_id 멱등성, CSRF + Host/Origin allowlist + nonce, 발행 reconcile 상태 7개, input_hash, evidence manifest가 모두 같은 강도로 요구된다. 각각은 타당하지만 A0부터 전부 하면 첫 사용이 늦어진다.
- 또 "Each feature must define transaction boundary and unique keys before implementation"([ARCHITECTURE.md#L58](../docs/ARCHITECTURE.md#L58))은 설계 작업을 에이전트에게 넘기는 문장이다.
- **제안**: 멱등성은 **turn / finish / review rate / bridge import / TIL publish**에만 필수로 두고, 나머지는 SHOULD로 내린다. 보안 중 loopback 바인딩과 Origin/Host 검사는 A0 필수(DNS rebinding 방어)로, nonce/CSRF는 A1로 둔다.

## 🟡 M6. AGENTS.md에 실무 정보가 없다
- 규칙만 있고 **레포 디렉터리 구조, 설치·실행·테스트 명령, 버전 고정**이 없다. AGENTS.md의 일반적인 역할은 이쪽이다.
- **제안**: 아래 섹션을 추가하고, Phase A0 1단계(scaffold)에서 에이전트가 직접 채우게 한다.
  ```
  ## Repository layout   (backend/, frontend/, seeds/, docs/, tests/)
  ## Commands            (setup, dev, test, e2e, migrate, lint)
  ## Pinned versions     (Python, Node, FastAPI, SQLAlchemy, py-fsrs ...)
  ```

---

## 🟢 Minor

- **m1. Review를 Study 모드로 라우팅**([UX_SPEC.md#L14](../docs/UX_SPEC.md#L14)): FSRS 리뷰는 "답 숨김 → 공개 → 4단계 평가"라는 카드 UI 흐름이다. 대화 컴포넌트 안에 억지로 넣으면 오히려 복잡해진다. 컴포넌트는 공유하되 Review 화면은 별도로 두는 편이 낫다.
- **m2. Settings 이중 소스**: "로컬 YAML"과 `PATCH /api/settings`가 함께 있으면 앱이 YAML을 다시 쓰는 구조가 된다(주석 손실, 동시 편집 문제). YAML은 부트스트랩 기본값(읽기 전용)으로만 쓰고 런타임 설정은 SQLite에 두는 쪽을 권장한다.
- **m3. L3 판정**: "credible user practice evidence"는 주관적이다. 어떤 artifact verification 값이 credible인지 enum으로 정한다.
- **m4. 플랫폼**: "Windows local-first"는 ARCHITECTURE 한 곳에만 적혀 있다. OS keyring, `gh` 설치 여부, SQLite FTS5 trigram 지원(파이썬 번들 SQLite 버전) 같은 Windows 특이사항을 정리한 체크 항목이 필요하다.
- **m5. 문서 메타**: 개별 docs에 버전과 날짜가 없다. 상단에 `v4 · 2026-12-16 · owner-of: …` 한 줄을 권장한다.
- **m6. PRD 통합본**: docs 13개를 그대로 합친 생성물이다. 레포에 같이 두면 ① 두 개의 진실 원천이 생겨 수정할 때 drift가 생기고 ② 에이전트가 같은 내용을 두 번 읽어 컨텍스트를 낭비한다. 필요하면 `scripts/build_prd.sh`로 생성하고 `.gitignore`에 넣는 방식을 권장한다.
- **m7. START_HERE_KO와 README의 역할 중복**: 둘 다 시작 가이드다. README는 레포 소개와 문서 맵, START_HERE는 한국어 제품 요약으로 역할을 나누는 게 좋다.

---

## 부록 A. 반영 시 core 테이블 제안 (A0~A1)

```
concepts(id, key UNIQUE, track_key, title, aliases_json, priority, estimated_minutes, seed_version, archived)
concept_objectives(id, concept_id, key, description, required, archived, UNIQUE(concept_id,key))
concept_edges(source_id, target_id, kind, UNIQUE(source_id,target_id,kind))
study_sessions(id, mode, status, primary_concept_id?, parent_session_id?, bridge_id?, started_at, ended_at, row_version, close_evidence_hash)
session_concepts(session_id, concept_id, link_source, UNIQUE(session_id,concept_id))
session_messages(id, session_id, ordinal, role, origin, body, created_at, UNIQUE(session_id,ordinal))
turn_requests(id, session_id, request_id UNIQUE, user_message_id, attempt_no, status, provider, model, error_code?, assistant_message_id?, started_at, finished_at)
questions(id, concept_id, card_key?, content_version, prompt, rubric_json, task_type, source_refs_json, retrospective BOOL, created_at)   -- immutable once used
question_objectives(question_id, objective_id)
attempts(id, question_id, session_id?, message_id?, answer, origin, assistance, assistance_reason, timing, transfer, ai_verdict, effective_verdict, evaluator_model?, prompt_version?, needs_review, request_id UNIQUE, created_at)
attempt_objective_results(attempt_id, objective_id, ai_verdict, effective_verdict, quote?, quote_start?, quote_end?)
assessment_corrections(id, attempt_id, objective_id?, old_verdict, new_verdict, reason, created_at)   -- append-only
review_cards(id, question_id, card_key, content_version, active, fsrs_state_json, fsrs_version, due_at, row_version, UNIQUE(card_key) WHERE active)
review_events(id, card_id, attempt_id, rating, reviewed_at, prior_state_json, next_state_json, request_id UNIQUE, UNIQUE(card_id,attempt_id))
session_summaries(id, session_id UNIQUE, markdown, evidence_refs_json, status, input_hash, generator: model|template|imported)
concept_notes(id, concept_id, revision, markdown, user_edited, evidence_refs_json, created_at, UNIQUE(concept_id,revision))
sources(id, title, url?, excerpt?, provenance, content_hash, retrieved_at?)   -- A1
```

## 부록 B. 반영 후 수정할 착수 프롬프트 (초안)

```
Read AGENTS.md, then docs/MVP_SPEC.md. Implement Phase A0 only and stop.
A0 exit criteria = the test IDs listed in docs/ACCEPTANCE_TESTS.md for A0.
Use seeds/*.yaml as the only source of curriculum content; do not invent concepts or IDs.
Enums must come from docs/DATA_MODEL.md#enumerations.
If two documents conflict, stop and report the conflict; do not edit docs or pick one silently.
Provider: Offline + Mock only in A0. SIWC is a separate spike branch.
Report: changed files, commands run, test results, deviations, open questions.
```

---

## 결론

제품 방향, 원칙(증거 기반 숙련도, 원본 보존, 유료 fallback 금지, 안전한 Git 발행)과 위험 인식 수준은 좋다. 문제는 **내용이 아니라 구조**에 있다.
(1) 핵심 경로가 미검증 provider에 걸려 있고, (2) Phase 경계와 엔티티 정체성이 문서마다 다르게 정의되며, (3) 같은 규칙이 여러 곳에 흩어져 drift가 이미 생기고 있다.
C1~C5와 M3(시드 데이터 파일)를 반영한 v4.1을 만든 뒤 Astra에 넘기는 것을 권장한다.
