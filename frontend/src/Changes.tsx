import { useState } from "react";
import { api, go, type Row } from "./api";
import { verdicts } from "./Review";
export function Remove({
  path,
  name,
  version,
  done,
}: {
  path: string;
  name: string;
  version?: number;
  done: () => void;
}) {
  const [error, set] = useState("");
  return (
    <>
      <button
        className="danger"
        onClick={async () => {
          if (
            !confirm(
              name +
                "을 삭제할까요? 연결된 기록에 영향을 줄 수 있으며 Git 등 원격 사본은 삭제되지 않습니다.",
            )
          )
            return;
          try {
            await api(
              path +
                "?confirm=true" +
                (version ? "&expected_row_version=" + version : ""),
              undefined,
              "DELETE",
            );
            done();
          } catch (e) {
            set(String(e));
          }
        }}
      >
        {name} 삭제
      </button>
      {error && <p role="alert">{error}</p>}
    </>
  );
}
export function Amend({ a, refresh }: { a: Row; refresh: () => void }) {
  const [error, set] = useState("");
  const last = a.evaluations.at(-1);
  return (
    <details>
      <summary>평가 정정 및 답변 관리</summary>
      {last && (
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            const form = new FormData(e.currentTarget);
            try {
              await api("attempts/" + a.id + "/corrections", {
                objectives: last.objectives.map((o: Row) => ({
                  objective_id: o.objective_id,
                  verdict: form.get(o.objective_id),
                })),
                reason: form.get("reason"),
                misconception_ids: JSON.parse(last.misconception_ids_json),
              });
              refresh();
            } catch (e) {
              set(String(e));
            }
          }}
        >
          {last.objectives.map((o: Row) => (
            <label key={o.objective_id}>
              {a.rubric
                .find((r: Row) => r.objective === o.objective_id)
                ?.expected.join(" · ")}
              <select name={o.objective_id} defaultValue={o.verdict}>
                {Object.keys(verdicts).map((k) => (
                  <option value={k} key={k}>
                    {verdicts[k]}
                  </option>
                ))}
              </select>
            </label>
          ))}
          <label>
            정정 또는 확인 사유
            <input required name="reason" />
          </label>
          <button>평가 확인 및 정정</button>
        </form>
      )}
      <Remove path={"attempts/" + a.id} name="답변 시도" done={refresh} />
      {error && <p role="alert">{error}</p>}
    </details>
  );
}
export function EditNote({
  concept,
  refresh,
}: {
  concept: Row;
  refresh: () => void;
}) {
  const [error, set] = useState("");
  const current = concept.notes.find((n: Row) => n.status === "accepted");
  const path = "notes/concepts/" + concept.id;
  async function save(url: string, data: Row, method = "POST") {
    try {
      await api(url, data, method);
      set("");
      refresh();
    } catch (e) {
      set(String(e));
    }
  }
  return (
    <>
      <details key={current?.id}>
        <summary>내 노트 편집</summary>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            save(
              path,
              {
                markdown: new FormData(e.currentTarget).get("markdown"),
                base_revision: current?.revision || 0,
              },
              "PATCH",
            );
          }}
        >
          <textarea
            aria-label="노트 본문"
            name="markdown"
            rows={10}
            required
            defaultValue={current?.markdown}
          />
          <button>새 버전 저장</button>
        </form>
      </details>
      {concept.notes
        .filter((n: Row) => n.status === "proposed")
        .map((n: Row) => (
          <section className="focus" key={n.id}>
            <h3>변경 제안 · 버전 {n.revision}</h3>
            <article>{n.diff}</article>
            <button
              onClick={() =>
                save(path + "/revisions/" + n.revision + "/accept", {})
              }
            >
              제안 수락
            </button>
            <button
              onClick={() =>
                save(path + "/revisions/" + n.revision + "/reject", {})
              }
            >
              거절
            </button>
          </section>
        ))}
      {error && <p role="alert">{error}</p>}
    </>
  );
}
export function SourceEditor({
  source,
  refresh,
}: {
  source: Row;
  refresh: () => void;
}) {
  const [error, set] = useState("");
  return (
    <>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          const form = new FormData(e.currentTarget);
          try {
            await api(
              "sources/" + source.id,
              {
                title: form.get("title"),
                url: form.get("url") || null,
                excerpt: form.get("excerpt") || null,
              },
              "PATCH",
            );
            refresh();
          } catch (e) {
            set(String(e));
          }
        }}
      >
        <label>
          자료 제목
          <input name="title" required defaultValue={source.title} />
        </label>
        <label>
          주소
          <input type="url" name="url" defaultValue={source.url} />
        </label>
        <label>
          직접 발췌
          <textarea name="excerpt" defaultValue={source.excerpt} />
        </label>
        <button>자료 수정</button>
      </form>
      {error && <p role="alert">{error}</p>}
      <Remove
        name="자료"
        path={"sources/" + source.id}
        done={() => go("intake")}
      />
    </>
  );
}
