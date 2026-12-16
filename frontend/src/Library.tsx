import { useState, useEffect } from "react";
import { api, all, go, type Row } from "./api";
type Refresh = () => void;
const types: Row = {
  concept: "개념",
  message: "대화",
  summary: "요약",
  note: "노트",
  source: "자료",
  practice: "실습",
  artifact: "산출물",
  til: "학습 일지",
};
export function Search() {
  const [q, set] = useState("");
  const [data, update] = useState<Row>({});
  const [error, fail] = useState("");
  const [type, filter] = useState("");
  const [cursor, move] = useState(0);
  useEffect(() => {
    let live = true;
    api(
      "search?" +
        new URLSearchParams({ q, types: type, cursor: String(cursor) }),
    )
      .then((r) => {
        if (live) update(r);
      })
      .catch((e) => fail(String(e)));
    return () => {
      live = false;
    };
  }, [q, type, cursor]);
  return (
    <>
      <h1>통합 검색</h1>
      <input
        autoFocus
        type="search"
        aria-label="통합 검색"
        placeholder="개념, 질문, 노트, 출처 검색"
        value={q}
        onChange={(e) => {
          set(e.target.value);
          move(0);
        }}
      />
      <select
        aria-label="검색 범위"
        onChange={(e) => {
          filter(e.target.value);
          move(0);
        }}
      >
        <option value="">전체</option>
        {Object.keys(types).map((k) => (
          <option key={k} value={k}>
            {types[k]}
          </option>
        ))}
      </select>{" "}
      {error}
      {!q && <p>최근 기록</p>}
      {data.items?.length === 0 && <p>일치하는 기록이 없습니다.</p>}
      {Object.keys(data.groups || {})
        .filter((k) => data.groups[k].length)
        .map((k) => (
          <section key={k}>
            <h2>{types[k]}</h2>
            {data.groups[k].map((r: Row) => {
              const chars = Array.from(r.snippet as string);
              return (
                <a
                  className="line"
                  key={r.id}
                  href={
                    "#" +
                    ((
                      {
                        practice: "labs",
                        message: "study",
                        summary: "study",
                        note: "concept",
                      } as Row
                    )[k] || k) +
                    "/" +
                    r.target +
                    (["practice", "artifact", "til"].includes(k)
                      ? ""
                      : "/" + r.id)
                  }
                >
                  <span>
                    {chars.slice(0, r.offset)}
                    <mark>{chars.slice(r.offset, r.offset + r.length)}</mark>
                    {chars.slice(r.offset + r.length)}
                  </span>
                  <small>{r.stamp.slice(0, 10)}</small>
                </a>
              );
            })}
          </section>
        ))}
      {cursor > 0 && (
        <button onClick={() => move(cursor - 50)}>이전 결과</button>
      )}
      {data.cursor != null && (
        <button onClick={() => move(data.cursor)}>다음 결과</button>
      )}
    </>
  );
}
function Counts({ r }: { r: Row }) {
  return (
    <span>
      평가 목표 {r.assessed}/{r.total}　독립 성공 {r.success}/{r.independent}
      　도움 {r.assisted}회　지연 정답 {r.delayed_correct}/{r.delayed}　적용
      정답 {r.transfer_correct}/{r.transfer}　오답 {r.incorrect} · 판단 어려움{" "}
      {r.unassessed} · 미평가 {r.pending}　반복 오해 {r.recurring.length}
    </span>
  );
}
export function Progress() {
  const [p, set] = useState<Row>({});
  useEffect(() => {
    api("progress")
      .then(set)
      .catch((e) => set({ error: String(e) }));
  }, []);
  return (
    <>
      <h1>학습 진행도</h1>
      <p>
        독립 성공에는 도움 없이 목표를 일부 충족한 답변도 포함합니다. 반복
        오해는 최근 30일의 서로 다른 세션을 기준으로 셉니다.
      </p>
      {p.error}
      {p.tracks?.map((r: Row) => (
        <details key={r.id} open={r.answers > 0}>
          <summary>{r.title}</summary>
          <Counts r={r} />
          {p.items
            .filter((x: Row) => x.track === r.id)
            .map((x: Row) => (
              <a className="line" key={x.id} href={"#concept/" + x.id}>
                <b>
                  {x.title} · {x.evidence.level}
                </b>
                <Counts r={x} />
                {x.next_due && (
                  <small>
                    다음 복습 {new Date(x.next_due).toLocaleDateString("ko-KR")}
                  </small>
                )}
              </a>
            ))}
        </details>
      ))}
    </>
  );
}
export function Filters({
  modes,
  update,
  mock,
}: {
  modes: Row;
  update: (r: Row[]) => void;
  mock: boolean;
}) {
  const [cs, set] = useState<Row[]>([]);
  useEffect(() => {
    all("concepts").then(set);
  }, []);
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        const params = new URLSearchParams();
        new FormData(e.currentTarget).forEach((v, k) => {
          if (v) params.set(k, String(v));
        });
        if (mock) params.set("include_mock", "true");
        update(await all("sessions?" + params));
      }}
    >
      <select name="mode" aria-label="모드 필터">
        <option value="">모든 모드</option>
        {Object.keys(modes).map((k) => (
          <option key={k} value={k}>
            {modes[k]}
          </option>
        ))}
      </select>
      <select name="concept_id" aria-label="개념 필터">
        <option value="">모든 개념</option>
        {cs.map((c) => (
          <option value={c.id} key={c.id}>
            {c.title_ko}
          </option>
        ))}
      </select>
      <input name="from" type="date" aria-label="시작일" />
      <input name="to" type="date" aria-label="종료일" />
      <button>필터 적용</button>
    </form>
  );
}
export function TopicLinks({ s, refresh }: { s: Row; refresh: Refresh }) {
  const [cs, set] = useState<Row[]>([]);
  const [error, fail] = useState("");
  async function link(id: string, remove = false) {
    try {
      await api(
        "sessions/" +
          s.id +
          "/concepts/" +
          id +
          "?expected_row_version=" +
          s.row_version,
        undefined,
        remove ? "DELETE" : "PUT",
      );
      refresh();
    } catch (e) {
      fail(String(e));
    }
  }
  return (
    <details
      onToggle={(e) => {
        if (e.currentTarget.open) all("concepts").then(set);
      }}
    >
      <summary>연결된 개념 {s.links.length}개</summary>
      {s.links.map((c: Row) => (
        <div key={c.id}>
          <a href={"#concept/" + c.id}>{c.title_ko}</a>{" "}
          <button onClick={() => link(c.id, true)}>연결 해제</button>
        </div>
      ))}
      <select
        value=""
        aria-label="개념 연결"
        onChange={(e) => link(e.target.value)}
      >
        <option value="" disabled>
          개념 추가
        </option>
        {cs
          .filter((c) => !s.links.some((l: Row) => l.id === c.id))
          .map((c) => (
            <option key={c.id} value={c.id}>
              {c.title_ko}
            </option>
          ))}
      </select>
      {error}
    </details>
  );
}
export function RoadEdit({
  c,
  list,
  refresh,
}: {
  c?: Row;
  list?: Row[];
  refresh: Refresh;
}) {
  const [error, fail] = useState("");
  const [track, set] = useState("cs");
  async function save(form: FormData) {
    const b = Object.fromEntries(form);
    try {
      if (!c) {
        const r = await api("concepts", {
          ...b,
          id: track + "." + b.slug,
          track_id: track,
          estimated_minutes: Number(b.estimated_minutes),
        });
        go("concept/" + r.id);
      } else if (b.description_ko) {
        await api("concepts/" + c.id + "/objectives", {
          id: c.id + ".o." + b.slug,
          description_ko: b.description_ko,
          origin: "user",
          required: !!b.required,
        });
        refresh();
      } else {
        await api(
          "concepts/" + c.id,
          {
            priority_override: b.priority || null,
            user_aliases: String(b.aliases)
              .split(",")
              .map((x) => x.trim())
              .filter(Boolean),
            archived: !!b.archived,
          },
          "PATCH",
        );
        refresh();
      }
      fail("");
    } catch (e) {
      fail(String(e));
    }
  }
  return (
    <details>
      <summary>{c ? "우선순위·별칭·목표 편집" : "개념 추가"}</summary>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          save(new FormData(e.currentTarget));
        }}
      >
        {!c ? (
          <>
            <label>
              트랙
              <select value={track} onChange={(e) => set(e.target.value)}>
                {[...new Set(list?.map((x) => x.track_id))].map((k) => (
                  <option key={k}>{k}</option>
                ))}
              </select>
            </label>
            <label>
              개념 이름
              <input required name="title_ko" />
            </label>
            <label>
              식별자 {track}.<input required pattern="[a-z0-9_]+" name="slug" />
            </label>
            <label>
              예상 시간(분)
              <input
                type="number"
                min={1}
                defaultValue={25}
                name="estimated_minutes"
              />
            </label>
          </>
        ) : (
          <>
            <label>
              별칭(쉼표 구분)
              <input
                name="aliases"
                defaultValue={JSON.parse(c.user_aliases_json).join(", ")}
              />
            </label>
            <label>
              <input
                type="checkbox"
                name="archived"
                defaultChecked={!!c.archived}
              />{" "}
              보관 처리
            </label>
          </>
        )}
        <label>
          우선순위
          <select
            name="priority"
            defaultValue={c ? c.priority_override || "" : "P0"}
          >
            {c && <option value="">기본값 {c.priority}</option>}
            {["P0", "P1", "P2"].map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
        </label>
        <button>개념 저장</button>
      </form>
      {c && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            save(new FormData(e.currentTarget));
          }}
        >
          <label>
            목표 식별자 {c.id}.o.
            <input required name="slug" pattern="[a-z0-9_]+" />
          </label>
          <label>
            목표 내용
            <input required name="description_ko" />
          </label>
          <label>
            <input name="required" type="checkbox" />
            필수 목표
          </label>
          <button>목표 추가</button>
        </form>
      )}
      {error && <p role="alert">{error}</p>}
    </details>
  );
}
