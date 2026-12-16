import { useState, useEffect } from "react";
import { api, all, go, type Row } from "./api";

function Document({ text }: { text: string }) {
  return (
    <article className="paper">
      {text
        .split("\n")
        .map((s, i) =>
          s.startsWith("# ") ? (
            <h2 key={i}>{s.slice(2)}</h2>
          ) : s.startsWith("## ") ? (
            <h3 key={i}>{s.slice(3)}</h3>
          ) : (
            s && <p key={i}>{s}</p>
          ),
        )}
    </article>
  );
}
import { Publish, labels } from "./Publish";
export function Til({
  date,
  today,
  mode,
}: {
  date?: string;
  today: string;
  mode: string;
}) {
  const d = date || today,
    path = "til/" + d;
  const [log, set] = useState<Row>(),
    [list, L] = useState<Row[]>([]),
    [draft, D] = useState<Row>(),
    [note, N] = useState(""),
    [error, E] = useState(""),
    [busy, B] = useState(false);
  async function load() {
    const [r, rows] = await Promise.all([api(path), all("til")]);
    set(r);
    L(rows);
    D(undefined);
  }
  useEffect(() => {
    load().catch((e) => E(String(e)));
  }, [d]);
  async function act(
    fn: () => Promise<any>,
    msg = "저장했습니다.",
    refresh = true,
  ) {
    B(true);
    E("");
    N("");
    try {
      const result = await fn();
      if (refresh) await load();
      N(
        result?.result === "no_content"
          ? "답변이나 실습 기록, 또는 20자 이상의 학습 메시지가 필요합니다."
          : msg,
      );
    } catch (e) {
      E(String(e));
    } finally {
      B(false);
    }
  }
  const v = log?.current;
  function copy(text: string) {
    act(() => navigator.clipboard.writeText(text), "복사했습니다.", false);
  }
  function download() {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([draft!.body], { type: "text/markdown" }),
    );
    a.download = d + ".md";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  return (
    <>
      <div className="row">
        <h1>학습 일지</h1>
        <input
          aria-label="일지 날짜"
          type="date"
          value={d}
          onChange={(e) => e.target.value && go("til/" + e.target.value)}
        />
      </div>
      <div className="tabs">
        {list.map((r) => (
          <a
            aria-current={d === r.local_date ? "date" : undefined}
            key={r.id}
            href={"#til/" + r.local_date}
          >
            {r.local_date} · v{r.revision}
          </a>
        ))}
      </div>
      {note && <p role="status">{note}</p>}
      {error && <p role="alert">{error}</p>}
      {log && (
        <>
          <div className="row">
            <b>
              {v
                ? "버전 " +
                  v.revision +
                  (v.generator === "user" ? " · 직접 편집" : " · 자동 정리")
                : "아직 일지가 없습니다."}
            </b>
            <button
              disabled={busy}
              onClick={() =>
                act(
                  () => api(path + "/prepare", {}),
                  "학습 내용을 확인했습니다.",
                )
              }
            >
              {v ? "새 기록 반영" : "TIL 작성"}
            </button>
          </div>
          {v && (
            <>
              <Document text={v.markdown} />
              {log.blocked.length > 0 && (
                <p role="alert">발행 차단 · {log.blocked.join(", ")}</p>
              )}
              <details className="entry" key={"edit" + v.id}>
                <summary>마크다운 편집</summary>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const markdown = new FormData(e.currentTarget).get(
                      "markdown",
                    );
                    act(() =>
                      api(
                        path,
                        {
                          request_id: crypto.randomUUID(),
                          base_revision: v.revision,
                          markdown,
                        },
                        "PATCH",
                      ),
                    );
                  }}
                >
                  <textarea
                    aria-label="일지 원문"
                    rows={14}
                    name="markdown"
                    defaultValue={v.markdown}
                  />
                  <button disabled={busy}>새 버전 저장</button>
                </form>
              </details>
              <details className="entry" key={"refs" + v.id}>
                <summary>근거 확인 및 제외</summary>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const exclusions = new FormData(e.currentTarget).getAll(
                      "exclude",
                    );
                    act(() =>
                      api(
                        path,
                        {
                          request_id: crypto.randomUUID(),
                          base_revision: v.revision,
                          exclusions,
                        },
                        "PATCH",
                      ),
                    );
                  }}
                >
                  <p>
                    제외할 기록을 선택하세요. 나머지 기록으로 새 버전을 작성하며
                    이전 편집본은 보관합니다.
                  </p>
                  {log.items.map((r: Row) => (
                    <label key={r.id}>
                      <input
                        name="exclude"
                        value={r.id}
                        type="checkbox"
                        defaultChecked={JSON.parse(v.exclusions_json).includes(
                          r.id,
                        )}
                      />
                      {r.label}
                    </label>
                  ))}
                  <button disabled={busy}>제외하고 다시 작성</button>
                </form>
              </details>
              <h2>버전 기록</h2>
              {log.revisions.map((r: Row) => (
                <details
                  className="entry"
                  key={r.id}
                  open={r.status === "proposed"}
                >
                  <summary>
                    버전 {r.revision} ·{" "}
                    {r.status === "proposed"
                      ? "변경 제안"
                      : r.status === "accepted"
                        ? "확정"
                        : "거절"}{" "}
                    {r.stale && "재생성 필요"}
                  </summary>
                  {r.publications.map((x: Row) => (
                    <p key={x.id}>
                      {x.channel === "git" ? "Git" : "로컬 파일"} ·{" "}
                      {labels[x.status]} {x.local_commit_sha?.slice(0, 8)}
                      {x.status === "unknown" && r.id !== v.id && (
                        <button
                          disabled={busy}
                          onClick={() =>
                            act(
                              () =>
                                api(path + "/reconcile", {
                                  revision: r.revision,
                                }),
                              "원격 상태를 조회했습니다.",
                            )
                          }
                        >
                          이 버전의 원격 상태 확인
                        </button>
                      )}
                    </p>
                  ))}
                  <pre>{r.diff || r.markdown}</pre>
                  {r.status === "proposed" &&
                    ["accept", "reject"].map((k) => (
                      <button
                        key={k}
                        disabled={busy}
                        onClick={() =>
                          act(() =>
                            api(
                              path + "/revisions/" + r.revision + "/" + k,
                              {},
                            ),
                          )
                        }
                      >
                        {k === "accept" ? "제안 수락" : "제안 거절"}
                      </button>
                    ))}
                </details>
              ))}
              <h2>내보내기</h2>
              <Publish
                key={v.id}
                mode={mode}
                v={v}
                path={path}
                disabled={busy || !!log.blocked.length}
                refresh={load}
              />
              <button
                disabled={busy || !!log.blocked.length}
                onClick={() =>
                  act(async () => D(await api(path + "/velog")), "", false)
                }
              >
                Velog용 복사
              </button>
              {draft && (
                <div className="journal">
                  <h3>{draft.title}</h3>
                  <button onClick={() => copy(draft.title)}>제목 복사</button>
                  <p>{draft.tags.join(", ")}</p>
                  <button onClick={() => copy(draft.tags.join(", "))}>
                    태그 복사
                  </button>
                  <button onClick={() => copy(draft.body)}>본문 복사</button>
                  <button onClick={download}>다운로드</button>
                </div>
              )}
            </>
          )}
        </>
      )}
    </>
  );
}
