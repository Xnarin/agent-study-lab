# Agent Study Lab

2027년 상반기 AI Agent Engineer / Applied AI / AI Backend 취업 준비를 위한 개인용 로컬 학습 워크스페이스의 **명세와 시드 데이터** 저장소다. 명세 버전은 v4.1(2026-12-16)이고, 앱 코드는 아직 없다.

**공부는 사용자가, 기록·분류·복습 일정·TIL·발행은 시스템이.**

| 위치 | 내용 |
|---|---|
| [START_HERE_KO.md](START_HERE_KO.md) | 한국어 제품 요약과 사용 방식(비규범) |
| [AGENTS.md](AGENTS.md) | 코딩 에이전트용 지도: 규칙, 권한, 완료 기준, 명령 |
| [docs/INDEX.md](docs/INDEX.md) | 문서별 책임(SSOT), 우선순위, MUST/SHOULD/MAY, ID 규칙 |
| `docs/` | 규범 명세: 요구사항, 데이터 모델, API, enum·상태 전이, AI 튜터, 학습 설계, UX, 아키텍처, 연동, 인수 테스트, 구현 계획, 하네스 |
| `seeds/` | 전체 커리큘럼(12개 트랙, 145개 개념), 참고 자료, 상세 시드 3개 |
| `evals/` | 채점·튜터 행동 평가 데이터셋(라벨은 사용자 검토 전 초안) |
| `scripts/check_spec.py` | 문서·시드·평가 데이터 무결성 검사 |
| `review/` | v4 검토 메모와 v4.1 반영 결과(비규범) |

## 검사 실행
```
pip install pyyaml
python scripts/check_spec.py
```

## 구현 시작
[docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) §7의 착수 프롬프트를 코딩 에이전트에 그대로 전달한다. 첫 단계는 A0(핵심 학습 흐름 검증)이다.
