# Curriculum — 2027 H1 AI engineering

P0/P1/P2 are preparation priorities, not universal official hiring requirements. Seed the complete outline with stable IDs and prerequisites; detailed lessons added on demand. The user has prior project experience; use diagnosis to skip familiar parts. No domain selected, no finance target.

| Track | P0 | P1 | P2 |
|---|---|---|---|
| CS | arrays/hash/stack/queue/tree/graph, complexity, BFS/DFS, processes/threads/memory, concurrency/parallelism, blocking/async, HTTP/TCP/DNS/TLS, SQL/index/JOIN/transaction/ACID, races/locks | isolation/MVCC/deadlock, design principles | distributed consistency/CAP |
| Python | mutability/references/copy, OOP, exceptions, iterator/generator, typing/Pydantic, asyncio/event loop | GIL (runtime/version caveats), multiprocessing, decorator/context manager, pytest/mock | profiling |
| ML/DL | vectors/matrices/probability, supervised/unsupervised, train/validation/test, loss/gradient, overfitting, network/backprop, metrics, attention/Transformer | PyTorch training experiment | advanced RL |
| LLM | tokenization/embedding, next-token generation, context window, sampling, hallucination, structured output, prompt/context engineering | model selection, SFT/alignment, prefill/decode/KV cache | LoRA/quantization/serving |
| RAG | parsing/chunking, similarity, vector search/DB, retrieval-generation pipeline | BM25/hybrid/rerank, query rewrite/decompose, filters, Recall@K/MRR, Text-to-SQL/evaluation | ontology/KG/Graph RAG |
| Agent | workflow vs agent, loop/termination, tool calling/schema, orchestration, state/checkpoint, routing/planning, context | memory/MCP/HITL, multi-agent, failure/recovery | runtime/A2A |
| Evaluation | evaluation goals/dataset, task success, tool accuracy, deterministic checks, edge/failure/regression tests | LLM judge/bias, tracing, guardrails, prompt injection, simulation, cost/latency | red team/A-B |
| Backend | API/FastAPI, DB modeling/SQL, async I/O, timeout/retry, tests | auth/RBAC, Redis/queues, SSE/WebSocket, idempotency, limits/pools, system design | MSA |
| Infra | Git/Linux/Docker | cloud, CI/CD, secrets, logs/monitoring, LLMOps | Kubernetes/GPU/IaC |
| Project Deep Dive | ownership, why project, architecture/data flow, trade-offs, validation, real failures, limitations | cross-project and system design interview | specialized role drills |
| Coding Test | complexity, arrays/maps, sorting/search, BFS/DFS, problem solving and counterexamples | DP/greedy/heap/graph patterns | advanced algorithms as needed |
| Domain | not required until selected | selected domain workflow/data/metrics | industry-specific specialization |

## Seed contract
Each detailed concept: `id`, track, name/aliases(KO+EN), priority, prerequisites, estimated minutes, required objective IDs, verified or link-only source, one worked example, fixed question + rubric, typical misconception, optional application/practice. No generated unverified URLs. Prerequisite edges are a DAG; related edges may be cyclic.

## First three detailed seeds (initial implementation)
### cs.process_thread
- Objective p1: distinguish resource ownership/isolation and execution threads. p2: explain resource sharing and race risk.
- Example: two threads in one process share address space, but have separate execution context/stack; separate processes normally have separate virtual address spaces and can use explicit IPC/shared memory.
- Fixed question: 프로세스와 스레드의 차이를 자원 공유와 실행 관점에서 설명해 봐.
- Rubric: p1 process own address space/resources and thread execution unit; p2 threads share process resources and private stack/context. Partial if one point missing. Accept wording variation. Misconception: each thread has completely isolated heap.
- Application: two agent requests update one in-memory counter; what can go wrong? No execution assumed.
- Source link: https://docs.python.org/3/library/threading.html ; https://pages.cs.wisc.edu/~remzi/OSTEP/ (links, not claimed read by user).
### cs.async_concurrency
- Prerequisite cs.process_thread. Objective a1: distinguish concurrency/parallelism and async I/O. a2: explain why blocking the event loop stalls others.
- Example: two independent network waits overlap on one event loop if their operations yield; CPU-heavy work or blocking calls may prevent progress.
- Fixed question: 단일 스레드 이벤트 루프에서 비동기 I/O가 가능한 이유와 병렬 실행과의 차이는?
- Rubric: cooperative suspension at await when operation yields, overlapping wait; parallel means simultaneous execution, not required for concurrency; blocking synchronous call can stall loop. Misconception: async always creates threads or always speeds CPU work.
- Practice: predict and compare two sequential vs concurrent `asyncio.sleep` tasks with actual measured wall time; add blocking call. Record environment and result only when submitted.
- Source link: https://docs.python.org/3/library/asyncio.html
### ml.training_inference
- Objective m1: distinguish training parameter update vs inference using learned parameters. m2: explain loss/gradient and why validation differs from training.
- Example: simple linear classifier trained on examples, then applied to held-out samples; optimizer updates parameters during training, typical inference does not.
- Fixed question: 모델 학습과 추론의 차이를 파라미터, 손실함수, 데이터 관점에서 설명해 봐.
- Rubric: training uses objective/loss and optimizer to adjust parameters; inference computes outputs with learned parameters; held-out validation/test assess generalization. Partial if generalization omitted. Misconception: every model API request automatically trains the model.
- Application: an agent answer is wrong; distinguish prompt/retrieval changes from model training.
- Source link: https://d2l.ai/ ; https://huggingface.co/learn

## First week candidate sequence (one new topic default)
| Day | New topic candidate | Optional extension |
|---|---|---|
| 1 | process/thread (or skip if independently verified) | compare shared state |
| 2 | ML training/inference | tiny loss example |
| 3 | concurrency/async | asyncio timing |
| 4 | Python references/mutability | predict copy result |
| 5 | embedding/similarity | vector comparison |
| 6 | HTTP/REST | tool request shape |
| 7 | mixed delayed recall and project interview | add next concept only if useful |
Every day due review first and optional coding problem. Candidate order changes with prerequisite and diagnosis. Do not pretend one week completes all subjects.

Resources for expansion: Python https://docs.python.org/ko/3/ ; PostgreSQL https://www.postgresql.org/docs/ ; FastAPI https://fastapi.tiangolo.com/ ; HF LLM/Agents https://huggingface.co/learn ; LangGraph https://docs.langchain.com/oss/python/langgraph/overview ; OSTEP https://pages.cs.wisc.edu/~remzi/OSTEP/ . Verify current version before using version-sensitive claims.
