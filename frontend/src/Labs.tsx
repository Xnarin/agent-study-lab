import { useState, useEffect } from "react";
import { api, all, go, type Row } from "./api";
const kinds: Row = { lab: "실험", coding: "코딩테스트", projects: "프로젝트" };
const labels: Row = {
  matched: "예상과 일치",
  mismatched: "예상과 다름",
  inconclusive: "판단 보류",
  not_run: "실행 전",
  accepted: "통과",
  wrong_answer: "오답",
  time_limit: "시간 초과",
  runtime_error: "실행 오류",
  compile_error: "컴파일 오류",
  not_submitted: "제출 전",
  unknown: "미확인",
  user_reported: "사용자 보고",
  user_submitted: "사용자 제출",
};
const inputs: Row = {
  lab: {
    hypothesis_ko: "가설",
    expected_ko: "예상 결과",
    actual_ko: "실제 결과",
    environment_ko: "실험 환경",
  },
  coding: {
    platform: "플랫폼",
    problem_url: "문제 링크",
    reflection_ko: "내 실패 분석",
  },
  projects: {
    repo_ref: "저장소 주소 또는 폴더 이름",
    description_ko: "프로젝트 설명",
    user_role_ko: "내가 맡은 역할",
  },
};
function fields(f: HTMLFormElement) {
  return Object.fromEntries(
    [...new FormData(f)].filter(([, v]) => v !== ""),
  ) as Row;
}
function Form({
  kind,
  concepts,
  save,
  item = {},
  projects,
}: {
  kind: string;
  concepts: Row[];
  save: (v: Row) => void;
  item?: Row;
  projects: Row[];
}) {
  const project = kind === "projects",
    lab = kind === "lab",
    key = project ? "name" : "title",
    result = lab ? "outcome" : "judge_result";
  return (
    <form
      className="journal"
      onSubmit={(e) => {
        e.preventDefault();
        const f = e.currentTarget,
          v = fields(f);
        if (!project) {
          v.concept_ids = new FormData(f).getAll("concept_ids");
        }
        if (item.id) for (const k in inputs[kind]) v[k] ??= null;
        save(v);
      }}
    >
      <label>
        {project ? "프로젝트 이름" : "기록 제목"}
        <input name={key} required defaultValue={item[key]} />
      </label>
      {!project && (
        <>
          <label>
            연결할 개념
            <select
              name="concept_ids"
              multiple
              size={4}
              defaultValue={item.concept_ids ?? []}
            >
              {concepts.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.title_ko}
                </option>
              ))}
            </select>
          </label>
          {!item.id && projects.length > 0 && (
            <label>
              프로젝트
              <select name="project_id">
                <option value="">없음</option>
                {projects
                  .filter((a) => !a.archived)
                  .map((a) => (
                    <option value={a.id} key={a.id}>
                      {a.name}
                    </option>
                  ))}
              </select>
            </label>
          )}
        </>
      )}
      {Object.keys(inputs[kind]).map((k) => (
        <label key={k}>
          {inputs[kind][k]}
          {["repo_ref", "platform", "problem_url", "environment_ko"].includes(
            k,
          ) ? (
            <input
              name={k}
              type={k === "problem_url" ? "url" : "text"}
              defaultValue={item[k]}
            />
          ) : (
            <textarea name={k} defaultValue={item[k]} />
          )}
        </label>
      ))}
      {!project && (
        <label>
          {lab ? "실험 결과" : "채점 결과"}
          <select
            name={result}
            defaultValue={item[result] ?? (lab ? "not_run" : "unknown")}
          >
            {Object.keys(labels)
              .slice(...(lab ? [0, 4] : [4, 11]))
              .map((k) => (
                <option value={k} key={k}>
                  {labels[k]}
                </option>
              ))}
          </select>
        </label>
      )}
      <button className="primary">
        {item.id ? "수정 저장" : kinds[kind] + " 저장"}
      </button>
    </form>
  );
}
export function Attach({
  owner,
  refresh,
}: {
  owner: Row;
  refresh: () => Promise<void>;
}) {
  const [error, set] = useState("");
  return (
    <details>
      <summary>산출물 추가</summary>
      <form
        className="journal"
        onSubmit={async (e) => {
          e.preventDefault();
          let f = e.currentTarget;
          const body = new FormData(f);
          const file = body.get("file") as File;
          try {
            if (file.name) {
              if (file.size > 1000000 || body.get("content_text"))
                throw Error("1MB 이하 파일 한 개 또는 텍스트만 입력하세요.");
              body.delete("content_text");
              for (let k in owner) body.set(k, owner[k]);
              await api("artifacts", body);
            } else {
              const v = fields(f);
              delete v.file;
              await api("artifacts", {
                ...v,
                ...owner,
                include_in_export: v.include_in_export === "true",
              });
            }
            f.reset();
            set("저장했습니다.");
            await refresh();
          } catch (e) {
            set(String(e));
          }
        }}
      >
        <label>
          산출물 제목
          <input required name="title" />
        </label>
        <label>
          유형
          <select
            name="kind"
            defaultValue={owner.project_id ? "project_doc" : "code"}
          >
            {Object.entries({
              code: "코드",
              output: "출력",
              prediction: "예측",
              solution: "풀이",
              project_doc: "프로젝트 문서",
              other: "기타",
            }).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        </label>
        <label>
          텍스트 붙여넣기
          <textarea name="content_text" />
        </label>
        <label>
          또는 텍스트 파일 한 개 (1MB 이하)
          <input name="file" type="file" />
        </label>
        <label>
          <input name="include_in_export" type="checkbox" value="true" />{" "}
          내보내기에 포함
        </label>
        <button>산출물 저장</button>
        <p role="status">{error}</p>
      </form>
    </details>
  );
}
export function Labs({ focus, session }: { focus?: string; session?: string }) {
  const [kind, setKind] = useState("lab"),
    [projects, P] = useState<Row[]>([]),
    [rows, R] = useState<Row[]>([]),
    [concepts, C] = useState<Row[]>([]),
    [error, E] = useState(""),
    [version, V] = useState(0),
    [goals, G] = useState<Row[]>([]),
    [record, S] = useState("");
  const project = kind === "projects",
    path = project ? "projects" : "practice";
  async function load() {
    const [r, p, c] = await Promise.all([
      all("practice"),
      all("projects"),
      all("concepts"),
    ]);
    P(p);
    R(r);
    C(c);
  }
  useEffect(() => {
    load().catch((e) => E(String(e)));
  }, []);
  useEffect(() => {
    const r = rows.find((a) => a.id === focus);
    if (r) setKind(r.kind);
  }, [rows, focus]);
  async function act(fn: () => Promise<unknown>) {
    try {
      E("");
      await fn();
      await load();
    } catch (e) {
      E(String(e));
    }
  }
  if (!concepts.length) return <p>{error || "기록 불러오는 중"}</p>;
  return (
    <>
      <h1>실습 기록</h1>
      <p>
        실험과 풀이 과정을 남기세요. 첨부한 코드와 문서는 실행하지 않습니다.
      </p>
      <div className="tabs">
        {Object.keys(kinds).map((k) => (
          <button key={k} aria-pressed={k === kind} onClick={() => setKind(k)}>
            {kinds[k]}
          </button>
        ))}
      </div>
      {error && <p role="alert">{error}</p>}
      <details
        key={kind + version}
        className="entry"
        open={!!session && !project}
      >
        <summary>{kinds[kind]} 추가</summary>
        <Form
          {...{ kind, concepts, projects }}
          save={(v) =>
            act(() =>
              api(path, project ? v : { kind, ...v, session_id: session }).then(
                () => V((n) => n + 1),
              ),
            )
          }
        />
      </details>
      {(project ? projects : rows.filter((a) => a.kind === kind)).map((a) => (
        <details
          className="entry"
          key={a.id}
          open={focus === a.id || undefined}
        >
          <summary>
            {a.title ?? a.name}{" "}
            <small>
              {a.archived ? "보관됨" : labels[a.outcome ?? a.judge_result]}{" "}
              {labels[a.verification]}
            </small>
          </summary>
          {Object.keys(inputs[kind]).map(
            (k) =>
              a[k] && (
                <p key={k}>
                  <b>{inputs[kind][k]}</b>　{a[k]}
                </p>
              ),
          )}
          {a.concept_ids?.map((cid: string) => (
            <a key={cid} href={"#concept/" + cid}>
              {concepts.find((c) => c.id === cid)?.title_ko}{" "}
            </a>
          ))}
          {a.session_id && <a href={"#study/" + a.session_id}>연결된 학습</a>}
          {a.artifacts.map((b: Row) => (
            <p key={b.id}>
              <a href={"#artifact/" + b.id}>{b.title}</a> · 사용자 제출
            </p>
          ))}
          <Attach
            owner={{ [project ? "project_id" : "practice_id"]: a.id }}
            refresh={load}
          />
          <details>
            <summary>수정</summary>
            <Form
              {...{ kind, concepts, projects, item: a }}
              save={(v) => act(() => api(path + "/" + a.id, v, "PATCH"))}
            />
          </details>
          {project ? (
            <>
              <form
                className="journal"
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  act(async () => {
                    const s = await api("sessions", {
                      mode: "deep_dive",
                      concept_id: f.get("cid"),
                      project_id: a.id,
                      artifact_ids: f.getAll("ids"),
                    });
                    go("study/" + s.id);
                  });
                }}
              >
                {!a.archived && (
                  <>
                    <label>
                      탐구할 개념
                      <select name="cid">
                        {concepts.map((c) => (
                          <option key={c.id} value={c.id}>
                            {c.title_ko}
                          </option>
                        ))}
                      </select>
                    </label>
                    {a.artifacts
                      .filter((b: Row) => !b.session_id)
                      .map((b: Row) => (
                        <label key={b.id}>
                          <input type="checkbox" name="ids" value={b.id} />
                          {b.title}
                        </label>
                      ))}
                    <button>심층 탐구 시작</button>
                  </>
                )}
              </form>
              <button
                onClick={() =>
                  act(() =>
                    api(path + "/" + a.id, { archived: !a.archived }, "PATCH"),
                  )
                }
              >
                {a.archived ? "보관 해제" : "보관"}
              </button>
            </>
          ) : (
            <>
              {a.kind === "coding" &&
                a.reflection_ko &&
                a.concept_ids.length > 0 && (
                  <details>
                    <summary>실패 분석을 복습 카드로 만들기</summary>
                    <form
                      className="journal"
                      onSubmit={(e) => {
                        e.preventDefault();
                        let v = fields(e.currentTarget);
                        act(async () => {
                          await api("questions", {
                            ...v,
                            confirmed: true,
                            practice_id: a.id,
                          });
                          go("concept/" + v.concept_id);
                        });
                      }}
                    >
                      <label>
                        개념
                        <select
                          name="concept_id"
                          required
                          defaultValue=""
                          onChange={async (e) => {
                            S(a.id);
                            G(
                              (await api("concepts/" + e.target.value))
                                .objectives,
                            );
                          }}
                        >
                          <option disabled value="">
                            선택
                          </option>
                          {a.concept_ids.map((x: string) => (
                            <option key={x}>{x}</option>
                          ))}
                        </select>
                      </label>
                      <label>
                        학습 목표
                        <select name="objective_id" required>
                          {record === a.id &&
                            goals.map((o) => (
                              <option key={o.id} value={o.id}>
                                {o.description_ko}
                              </option>
                            ))}
                        </select>
                      </label>
                      <label>
                        복습 질문
                        <input name="prompt_ko" required />
                      </label>
                      <label>
                        기대 답변
                        <textarea
                          name="expected_answer_ko"
                          required
                          defaultValue={a.reflection_ko}
                        />
                      </label>
                      <button>확인하고 카드 추가</button>
                    </form>
                  </details>
                )}
              <button
                onClick={() =>
                  confirm(
                    a.title +
                      " 기록을 삭제할까요? 원격 Git 사본은 삭제되지 않습니다.",
                  ) &&
                  act(() =>
                    api(
                      path + "/" + a.id + "?confirm=true",
                      undefined,
                      "DELETE",
                    ),
                  )
                }
              >
                기록 삭제
              </button>
            </>
          )}
        </details>
      ))}
    </>
  );
}
