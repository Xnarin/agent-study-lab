# Curriculum

> v4.1 · 2026-12-16 · Normative · Owns: curriculum scope and priorities, seed file layout and schema, template objective/question for outline concepts, deep-dive template prompts.
> The curriculum **data** lives only in `seeds/`. This document never repeats concept lists; read `seeds/curriculum.yaml`.

## 1. Scope
Preparation for 2027 H1 hiring as AI Agent Engineer / Applied AI / AI Backend at Korean large enterprises, affiliates and mid-size companies; finance excluded, other industries undecided. P0/P1/P2 are preparation priorities, not official hiring requirements. The learner has prior project experience; check questions let them skip familiar parts.

Tracks (in `seeds/curriculum.yaml`): CS, Python, ML/DL, LLM, RAG, Agent, Evaluation, Backend, Infra, Project Deep Dive, Coding Test, Domain. The Domain track is disabled until the user selects a domain. Coding test practice uses external platforms; the app records links, solutions and failure analysis only. Aptitude tests are an optional checklist (R-APT-01).

- **R-CUR-01** · MUST · A0 · F01 — `seeds/curriculum.yaml` contains every track and concept of the v4 outline with stable IDs, priorities, estimated minutes, prerequisites and related edges; `start_sequence` holds the first-week candidate order.
- **R-CUR-02** · MUST · A0 · F01 — Three detailed seeds exist from the start: `cs.process_thread`, `cs.async_concurrency`, `ml.training_inference`, each with objectives, prior knowledge, fixed review questions with rubrics and expected answers, representative misconceptions, a worked example, an application/practice question and sources.
- **R-CUR-03** · MUST · A0 · F01 — Seeds contain no generated or unverified URLs. Every URL is in `seeds/sources.yaml` as `link_only` with the date its reachability was checked; reachability is not a claim that content was reviewed (U-SRC-01).
- **R-CUR-04** · MUST · A0 · F01 — `python scripts/check_spec.py` passes: ID formats, uniqueness, reference integrity, prerequisite DAG, enum values, detailed-seed coverage of required objectives by card questions.
- **R-CUR-05** · MUST · A0 · F01 — The development agent never invents concepts, objectives, questions or sources outside `seeds/`. New content is added only by a user-approved seed change.

## 2. Files
```
seeds/
  curriculum.yaml          tracks, concepts (outline), edges, start_sequence
  sources.yaml             source registry (src.*)
  concepts/<concept_id>.yaml   detailed seeds (one file per concept)
```

## 3. Schemas

### 3.1 `curriculum.yaml`
```yaml
schema_version: 1
seed_version: 1            # bump when seed-owned content changes
start_sequence: [<concept_id>, ...]
tracks:
  - id: cs
    title_ko: 컴퓨터 과학
    title_en: Computer Science
    enabled: true                    # false only for domain
    sources: [src.ostep]             # optional track-level references
    concepts:
      - id: cs.process_thread        # prefix must equal track id
        ko: 프로세스와 스레드
        en: Process and thread
        priority: P0                 # enum priority
        minutes: 30
        aliases: [process, thread, 프로세스, 스레드]   # optional
        prereq: [cs.xxx]             # optional; prerequisite edges (source → this concept)
        related: [python.gil]        # optional; related edges
        detailed: true               # optional; true iff seeds/concepts/<id>.yaml exists
```
Concept order inside a track is the study order used by recommendation rule c/d.

### 3.2 `sources.yaml`
```yaml
schema_version: 1
sources:
  - id: src.python_threading
    title: "threading — Thread-based parallelism (Python documentation)"
    url: https://docs.python.org/3/library/threading.html
    provenance: link_only            # enum source_provenance
    link_checked: 2026-12-16         # HTTP reachability only
```

### 3.3 `concepts/<concept_id>.yaml`
```yaml
schema_version: 1
concept_id: cs.process_thread
summary_ko: ...
prior_knowledge_ko: [...]            # background assumed; prerequisite *edges* stay in curriculum.yaml
objectives:
  - id: cs.process_thread.o.ownership
    description_ko: ...
    required: true
worked_example_ko: |
  ...
misconceptions:
  - id: cs.process_thread.m.isolated_heap
    statement_ko: ...
    correction_ko: ...
    objectives: [cs.process_thread.o.sharing]
questions:
  - key: cs.process_thread.q.compare
    content_version: 1
    task_type: explanation           # enum task_type
    card: true                       # card-eligible fixed review question
    review_default: true             # create a card when the concept is studied
    transfer: false
    practice: false
    objectives: [cs.process_thread.o.ownership, cs.process_thread.o.sharing]
    prompt_ko: ...
    expected_answer_ko: ...
    rubric:
      - objective: cs.process_thread.o.ownership
        expected: [...]              # key ideas; also the self-assessment checklist
        partial: ...                 # when the verdict is partial
        accept: [...]                # acceptable alternative wording (optional)
        misconceptions: [cs.process_thread.m.isolated_heap]   # optional
    sources: [src.python_threading]
sources: [src.python_threading, src.ostep]
```
Rules checked by `scripts/check_spec.py`: every objective/misconception/question ID is prefixed by its concept; rubric objectives equal the question objectives; every required objective is covered by at least one `card: true` question; `transfer: true` or `practice: true` questions have `card: false`; reserved slugs `core`/`explain` are not used.

## 4. Outline concepts (no detailed seed)
- **R-CUR-06** · MUST · A0 · F01 — On seed load, every concept without a detailed file gets objective `<id>.o.core` (`origin = template`, required, `"<개념명>을(를) 정의·동작 원리·사용 이유·한계 중심으로 자기 말로 설명할 수 있다"`) and question `<id>.q.explain@1` (`origin = template`, `task_type = explanation`, `card = true`, `review_default = false`, prompt `"<개념명>을(를) 자기 말로 설명해 봐. 무엇이고, 어떻게 동작하며, 언제 쓰고, 어떤 한계가 있는지."`, rubric expected ideas `[정의, 동작 원리, 사용 이유/상황, 한계 또는 대안]`, expected answer `"상세 시드가 없는 개념입니다. 참고 자료나 튜터 설명과 비교해 스스로 점검하세요."`).
- **R-CUR-07** · MUST · A1 · F01 — With Native, outline concepts may get generated questions targeting `o.core`; Native may also propose additional objectives, carried in the `propose_note` output (kept in `ai_calls`) and created as `model_proposed` objectives only after the user accepts them in Knowledge.
- **R-CUR-08** · MUST · C · F01 — When a detailed seed later arrives for a concept, the template objective is archived, the template card is suspended (`suspend_reason = detailed_seed`) and earlier evidence stays visible as history.

## 5. Deep-dive template prompts (Offline and Bridge)
Used one at a time in `deep_dive` mode when no model is available; also included in Bridge packets for deep-dive sessions.
1. 이 기술(또는 프로젝트)을 실제로 어디에 썼고, 왜 그 선택을 했나?
2. 고려했던 대안은 무엇이고, 무엇을 기준으로 비교했나?
3. 실제로 실패하거나 예상과 달랐던 부분은 무엇이었고, 어떻게 확인했나?
4. 지금 다시 만든다면 무엇을 바꾸겠나? 그 이유는?
5. 이 선택의 한계와, 규모나 요구사항이 바뀌면 생길 문제는?

## 6. First-week sequence
`start_sequence` encodes the v4 first-week candidates: process/thread, ML training/inference, async/concurrency, Python references/mutability, embedding, HTTP. Day 7 of v4 (mixed delayed recall + project interview) is not a concept; it happens naturally through due reviews and an interview session. Every day: due reviews first, optional coding problem. The sequence adapts: studied concepts are skipped. One week does not complete any track.

## 7. Expansion references
Track-level `sources` point to official documentation (Python, PostgreSQL, FastAPI, Hugging Face Learn, LangGraph, OSTEP, PyTorch). Verify current versions before using version-sensitive claims.
