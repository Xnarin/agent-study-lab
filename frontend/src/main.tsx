import { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { api, all, go, type Row } from "./api";
import { Review, Checklist, verdicts } from "./Review";
import "./style.css";
import { Progress, Search, Filters, TopicLinks, RoadEdit } from "./Library";
import { EditNote, Amend, Remove, SourceEditor } from "./Changes";
import { Intake } from "./Intake";
import { StarMap } from "./StarMap";
import { Sky } from "./Sky";
import { Prose, Material } from "./Prose";
import { Ribbon, System } from "./Orbits";

const modes: Record<string, string> = {
  learn: "개념 학습",
  recall: "떠올리기",
  free: "자유 질문",
  practice: "실습",
  interview: "면접",
  deep_dive: "심층 탐구",
};
const label = (s: Row) => s.title_ko || "자유 질문";
const session = (id: string) => "study/" + id;
const group = (rows: Row[], key: string) =>
  Array.from(new Set(rows.map((r) => r[key]))).map((k) => ({
    name: k,
    rows: rows.filter((r) => r[key] === k),
  }));
function Pending({
  attempts,
  refresh,
}: {
  attempts: Row[];
  refresh: () => Promise<void>;
}) {
  const [selected, setSelected] = useState<string[]>([]);
  const [report, setReport] = useState("");
  const [busy, setBusy] = useState(false);
  const pending = attempts.filter((a) =>
    ["pending", "failed"].includes(a.evaluation_state),
  );
  async function evaluate() {
    setBusy(true);
    try {
      const r = await api("evaluations/run-pending", { attempt_ids: selected });
      setReport(
        r.items
          .map(
            (a: Row, i: number) =>
              i +
              1 +
              "번 " +
              (a.error ??
                (a.evaluation_state === "evaluated"
                  ? "평가 완료"
                  : "평가 실패")),
          )
          .join(" · "),
      );
      setSelected([]);
      await refresh();
    } catch (e) {
      setReport(String(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      {pending.length > 0 && (
        <details>
          <summary>대기 답변 모의 평가 ({pending.length})</summary>
          {pending.map((a) => (
            <label key={a.id}>
              <input
                type="checkbox"
                checked={selected.includes(a.id)}
                onChange={(e) =>
                  setSelected(
                    e.target.checked
                      ? [...selected, a.id]
                      : selected.filter((x) => x !== a.id),
                  )
                }
              />
              {a.answer_text}
            </label>
          ))}
          <button disabled={busy || !selected.length} onClick={evaluate}>
            선택한 답변 평가
          </button>
        </details>
      )}
      {report && <p role="status">{report}</p>}
    </>
  );
}
const provider = (mock: boolean) => (mock ? "모의(Mock)" : "오프라인");
function Budget({
  value,
  change,
}: {
  value: number;
  change: (n: number) => void;
}) {
  return (
    <div className="budget" role="group" aria-label="오늘 공부할 시간">
      {[25, 50, 90].map((n) => (
        <button aria-pressed={n === value} key={n} onClick={() => change(n)}>
          {n}분
        </button>
      ))}
    </div>
  );
}
function Empties({ names }: { names: (string | false)[] }) {
  const list = names.filter(Boolean) as string[];
  return list.length ? (
    <div className="empties">
      <small>아직 기록 없음</small>
      {list.map((n) => (
        <h2 key={n}>{n}</h2>
      ))}
    </div>
  ) : null;
}
function History({ items }: { items: Row[] }) {
  return items.length ? (
    <>
      {group(items, "date").map((g) => (
        <section key={g.name}>
          <h3>{g.name}</h3>
          {g.rows.map((s) => (
            <a className="line" key={s.id} href={"#" + session(s.id)}>
              <b>{label(s)}</b>
              <span>
                {s.is_mock ? "모의(Mock) · " : ""}
                {modes[s.mode]} · {s.status === "completed" ? "완료" : "이어서"}
              </span>
            </a>
          ))}
        </section>
      ))}
    </>
  ) : (
    <p>학습을 시작하면 여기에 기록이 쌓입니다.</p>
  );
}
function Result({ a }: { a: Row }) {
  return (
    <div className="result">
      <small>
        {
          (
            {
              application: "적용",
              explanation: "설명",
              recall: "회상",
              engineering: "설계",
            } as Row
          )[a.task_type]
        }{" "}
        ·{" "}
        {
          (
            {
              immediate: "학습 직후",
              delayed: "지연 회상",
              unspecified: "일반",
            } as Row
          )[a.timing]
        }{" "}
        · {a.assistance === "none" ? "도움 없음" : "도움 받음"}
      </small>
      {a.evaluations.length ? (
        a.evaluations.map((e: Row) => (
          <p key={e.id}>
            <strong>
              {
                (
                  {
                    self: "자기평가",
                    correction: "직접 정정",
                    bridge_model: "Bridge",
                    native_model: "Native",
                    mock: "모의 평가",
                  } as Row
                )[e.evaluator_kind]
              }
              {e.needs_confirmation ? " · 검토 필요" : ""} ·{" "}
              {verdicts[e.verdict]}
            </strong>{" "}
            {e.feedback_ko}
          </p>
        ))
      ) : (
        <p>
          {
            (
              {
                pending: "평가 대기",
                failed: "평가 실패",
                declined: "평가 보류",
              } as Row
            )[a.evaluation_state]
          }
        </p>
      )}
    </div>
  );
}
function Context({ c, hide = false }: { c: Row; hide?: boolean }) {
  return (
    <>
      <h3>학습 목표</h3>
      <p>
        <strong className="lv">{c.evidence.level}</strong>
        {" · "}
        {c.evidence.covered.length}/
        {c.objectives.filter((o: Row) => o.required).length} 목표 독립 확인{" "}
        {c.evidence.needs_review && "· 재검토 필요"}
      </p>
      {c.objectives.map((o: Row) => {
        const last = c.evidence.latest[o.id];
        return (
          <p
            key={o.id}
            className={
              "goal" + (c.evidence.covered.includes(o.id) ? " covered" : "")
            }
          >
            {c.evidence.covered.includes(o.id) && (
              <span className="sr-only">확인됨 · </span>
            )}
            {o.description_ko}{" "}
            {last && (
              <small>
                {last.evaluator === "self"
                  ? "자기평가"
                  : last.evaluator === "correction"
                    ? "직접 정정"
                    : "모델 평가"}{" "}
                · {verdicts[last.verdict]}
              </small>
            )}
          </p>
        );
      })}
      {!hide && (
        <>
          {c.prior && (
            <details>
              <summary>이전 학습 요약</summary>
              <DocumentText text={c.prior.markdown} />
            </details>
          )}
          {c.misconceptions.length > 0 && (
            <details>
              <summary>흔한 오해</summary>
              {c.misconceptions.map((m: Row) => (
                <div key={m.id} id={m.id} className="myth">
                  <p>
                    <small>오해</small>
                    <s>{m.statement_ko}</s>
                  </p>
                  <p>
                    <small>바로잡기</small>
                    {m.correction_ko}
                  </p>
                </div>
              ))}
            </details>
          )}
          <h3>참고 자료</h3>
          {c.sources.map((r: Row) => (
            <p key={r.id}>
              <a href={r.url} target="_blank" rel="noopener noreferrer">
                {r.title}
              </a>{" "}
              <small className="meta">
                {r.provenance === "link_only" ? "링크만" : "직접 발췌"} ·{" "}
                <a href={"#source/" + r.id}>자료 관리</a>
              </small>
            </p>
          ))}
        </>
      )}
    </>
  );
}
function DocumentText({ text }: { text: string }) {
  return (
    <article className="prose">
      <Prose text={text} />
    </article>
  );
}
import { Labs, Attach } from "./Labs";
import { Til } from "./Til";
import { LogSettings } from "./Publish";
function App() {
  const [route, setRoute] = useState(location.hash.slice(1) || "today");
  const [view, id, focus] = route.split("/");
  useEffect(() => {
    function shortcut(e: KeyboardEvent) {
      if (
        e.ctrlKey &&
        e.key.toLowerCase() === "k" &&
        !(e.target as HTMLElement).closest(
          "input,textarea,select,[contenteditable]",
        )
      ) {
        e.preventDefault();
        go("search");
      }
    }
    window.addEventListener("keydown", shortcut);
    return () => window.removeEventListener("keydown", shortcut);
  }, []);
  const [cfg, setCfg] = useState<Row>({});
  const [today, setToday] = useState<Row>({});
  const [data, setData] = useState<Row>({});
  const [concept, setConcept] = useState<Row>();
  const [list, setList] = useState<Row[]>([]);
  const [query, setQuery] = useState("");
  const [budget, setBudget] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [once, setOnce] = useState(false);
  const [draft, setDraft] = useState("");
  const [submit, setSubmit] = useState(true);
  const [toast, setToast] = useState("");
  const [live, setLive] = useState("");
  const [ready, setReady] = useState(false);
  // bumps on every hash change so a revisit of the same route reloads
  const [visit, setVisit] = useState(0);
  useEffect(() => {
    if (
      ready &&
      view === "study" &&
      data.row_version > 1 &&
      data.status === "active"
    ) {
      // scroll-padding on the page keeps it clear of the sticky composer
      [...document.querySelectorAll(".talk > .message")]
        .pop()
        ?.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  }, [ready, view, data.row_version, data.status]);
  useEffect(() => {
    function change() {
      if (location.hash !== "#today") setToast("");
      setRoute(location.hash.slice(1) || "today");
      setVisit((v) => v + 1);
      setReady(false);
      setOnce(false);
      setDraft("");
      setQuery("");
      setError("");
      setLive("");
      window.scrollTo(0, 0);
    }
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  async function load() {
    const [settings, native, home] = await Promise.all([
      api("settings"),
      api("auth/native/status"),
      api("today" + (budget ? "?budget=" + budget : "")),
    ]);
    if ((location.hash.slice(1) || "today") !== route) return;
    setCfg({ ...settings, native });
    setToday(home);
    if (view === "study") {
      const s = await api(
        "sessions/" + id + (settings.mock_enabled ? "?include_mock=true" : ""),
      );
      const c = s.primary_concept_id
        ? await api("concepts/" + s.primary_concept_id)
        : undefined;
      if (location.hash.slice(1) !== route) return;
      setData(s);
      setConcept(c);
      setSubmit(true);
    } else if (view === "concept") setConcept(await api("concepts/" + id));
    else if (view === "artifact") setData(await api("artifacts/" + id));
    else if (view === "source") setData(await api("sources/" + id));
    else if (view === "history")
      setList(
        await all(
          "sessions" + (settings.mock_enabled ? "?include_mock=true" : ""),
        ),
      );
    else if (view === "library" || view === "roadmap")
      setList(await all("concepts?include=evidence"));
    if ((location.hash.slice(1) || "today") === route) setReady(true);
  }
  useEffect(() => {
    load().catch((e) => setError(String(e)));
  }, [route, budget, visit]);
  useEffect(() => {
    if (ready && focus) {
      const el = document.getElementById(focus);
      if (el instanceof HTMLDetailsElement) el.open = true;
      el?.scrollIntoView({ block: "center" });
    }
  }, [ready, focus]);
  const path = "sessions/" + id;
  const turn = data.turn;
  const streaming =
    view === "study" &&
    ready &&
    ["pending", "streaming"].includes(turn?.status);
  useEffect(() => {
    if (!streaming) return;
    let active = true;
    const source = new EventSource(
      "/api/" +
        path +
        "/turns/" +
        turn.request_id +
        "/stream?include_mock=true",
    );
    source.addEventListener("delta", (e) =>
      setLive((old) => old + JSON.parse((e as MessageEvent).data)),
    );
    function done() {
      source.close();
      if (active) {
        setLive("");
        load().catch((e) => setError(String(e)));
      }
    }
    source.addEventListener("done", done);
    source.onerror = done;
    return () => {
      active = false;
      source.close();
    };
  }, [streaming, turn?.request_id, path]);
  async function run(fn: () => Promise<unknown>) {
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      await fn();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }
  function start(
    cid?: string,
    mode = "learn",
    parent?: string,
    familiar = false,
  ) {
    return run(async () => {
      const s = await api("sessions", {
        concept_id: cid,
        mode,
        parent_session_id: parent,
        familiar,
        time_budget_minutes: today.budget,
      });
      go(session(s.id));
    });
  }
  function change(action: string, fields: Row = {}) {
    return run(async () => {
      await api(path + "/actions", {
        action,
        expected_row_version: data.row_version,
        ...fields,
      });
      await load();
    });
  }
  function send() {
    return run(async () => {
      await api(path + "/turns", {
        body: draft,
        continue_once: once,
        expected_row_version: data.row_version,
        answer_to_question_id: submit ? data.pending?.question_id : undefined,
      });
      setOnce(false);
      setDraft("");
      await load();
    });
  }
  function save(fields: Row) {
    return run(async () => {
      const settings = await api("settings", fields, "PATCH");
      setCfg({ ...settings, native: await api("auth/native/status") });
      if (fields.default_time_budget_minutes)
        setBudget(fields.default_time_budget_minutes);
    });
  }
  const rec = today.recommendation;
  const mock = view === "study" ? data.is_mock : cfg.provider === "mock";
  const active = data.status === "active";
  const finished = data.status === "completed";
  const groups: [string, string[][]][] = [
    [
      "학습",
      [
        ["today", "오늘"],
        ["review", "복습"],
      ],
    ],
    [
      "기록",
      [
        ["history", "학습 기록"],
        ["labs", "실습 기록"],
        ["til", "TIL"],
      ],
    ],
    [
      "지식",
      [
        ["roadmap", "개념 지도"],
        ["progress", "진행도"],
        ["intake", "자료 가져오기"],
      ],
    ],
  ];
  const nav = [
    ...groups.flatMap((g) => g[1]),
    ["library", "개념 지도"],
    ["search", "통합 검색"],
    ["settings", "설정"],
  ];
  const here = (key: string) =>
    view === key || (key === "roadmap" && view === "library")
      ? "page"
      : undefined;
  return (
    <div className={"shell v-" + view}>
      <Sky />
      <Ribbon />
      <aside>
        <h1>
          <svg className="mark" viewBox="0 0 24 24" aria-hidden="true">
            <circle className="ring" cx="12" cy="12" r="9.5" />
            <path d="M12 3.5v4M12 16.5v4M3.5 12h4M16.5 12h4" />
            <circle className="dot" cx="12" cy="12" r="1.8" />
          </svg>
          Agent Study Lab
        </h1>
        <a className="find" href="#search" aria-current={here("search")}>
          통합 검색
          <kbd aria-hidden="true">Ctrl K</kbd>
        </a>
        {today.resume && (
          <a className="resume" href={"#" + session(today.resume.id)}>
            학습 이어가기
          </a>
        )}
        <nav>
          {groups.map(([name, items]) => (
            <div className="group" key={name}>
              <h2>{name}</h2>
              {items.map(([key, title]) => (
                <a key={key} href={"#" + key} aria-current={here(key)}>
                  {title}
                </a>
              ))}
            </div>
          ))}
        </nav>
        {today.recent?.length > 0 && (
          <div className="recent">
            <h3>최근 학습</h3>
            {today.recent.map((r: Row) => (
              <a key={r.id} href={"#" + session(r.id)}>
                {label(r)}
              </a>
            ))}
          </div>
        )}
        <a
          className="settings"
          href="#settings"
          aria-current={here("settings")}
        >
          설정
        </a>
      </aside>
      <main>
        <header>
          <span>{view === "study" ? "학습" : ""}</span>
          <strong className={mock ? "mock" : ""}>
            {(view === "study" ? data.provider_kind : cfg.provider) === "bridge"
              ? "Bridge"
              : provider(mock)}
          </strong>
        </header>
        {error && <p role="alert">{error}</p>}
        {ready && (
          <>
            {view === "today" && (
              <>
                <div className="row title">
                  <div>
                    <h1>오늘의 학습</h1>
                    {today.local_date && (
                      <small className="jd">
                        JD{" "}
                        {Math.round(
                          Date.parse(today.local_date) / 86400000 + 2440587.5,
                        )}{" "}
                        · {today.local_date}
                      </small>
                    )}
                  </div>
                  <Budget value={today.budget} change={setBudget} />
                </div>
                {toast && (
                  <p role="status">
                    학습을 저장했어요.{" "}
                    <a href={"#" + session(toast)}>요약 보기</a>
                  </p>
                )}
                {today.resume && (
                  <a
                    className="line resume"
                    href={"#" + session(today.resume.id)}
                  >
                    이어서 공부 · {label(today.resume)}
                  </a>
                )}
                <div className="today">
                  <section className="focus">
                    <System />
                    {rec ? (
                      <>
                        <h2>{rec.title_ko}</h2>
                        <small>
                          {rec.title_en} · 약 {rec.estimated_minutes}분 ·{" "}
                          {rec.reason}
                        </small>
                        <p>{rec.objectives[0]?.description_ko}</p>
                        <button
                          autoFocus
                          className="primary"
                          disabled={busy}
                          onClick={() => start(rec.id)}
                        >
                          학습 시작
                        </button>
                      </>
                    ) : (
                      <p>추천할 새 주제가 없습니다.</p>
                    )}
                    <a className="button" href="#library">
                      다른 주제 고르기
                    </a>
                    <button onClick={() => start(undefined, "free")}>
                      자유 질문
                    </button>
                  </section>
                  <div className="side">
                    <section className="panel">
                      <h2>복습</h2>
                      <b>
                        복습 예정 {today.due.length}개 · 약 {today.minutes}분
                      </b>
                      {today.due.length > 0 ? (
                        <a
                          className="button"
                          href={"#review/" + today.due.length}
                        >
                          복습 시작
                        </a>
                      ) : (
                        <small>오늘 예정된 카드가 없어요.</small>
                      )}
                    </section>
                    <section className="panel">
                      <h2>오늘의 일지</h2>
                      <a href={"#til/" + today.local_date}>
                        오늘의 TIL ·{" "}
                        {today.til.revision
                          ? "버전 " + today.til.revision
                          : today.til.closed
                            ? "기록 부족"
                            : "작성 전"}{" "}
                        {today.til.proposed && "변경 제안"}{" "}
                        {today.til.stale && "재생성 필요"}
                      </a>
                      <button
                        disabled={busy}
                        onClick={() =>
                          run(async () => {
                            const r = await api("day/close", {
                              local_date: today.local_date,
                            });
                            await load();
                            if (r.result === "til_prepared")
                              go("til/" + r.local_date);
                            else
                              setError(
                                "오늘의 기록이 부족해 일지를 작성하지 않았습니다.",
                              );
                          })
                        }
                      >
                        오늘 마치기
                      </button>
                    </section>
                  </div>
                </div>
                <h2>최근 학습</h2>
                <History items={today.recent} />
              </>
            )}
            {view === "review" && <Review cap={Number(id) || 100} />}
            {view === "intake" && (
              <>
                <h1>자료 가져오기</h1>
                <Intake />
              </>
            )}
            {view === "source" && (
              <>
                <h1>{data.title}</h1>
                <SourceEditor key={data.id} source={data} refresh={load} />
                <p>{data.excerpt}</p>
                <a href={data.url} target="_blank" rel="noopener noreferrer">
                  {data.url}
                </a>
              </>
            )}
            {view === "labs" && <Labs focus={id} session={focus} />}
            {view === "artifact" && (
              <>
                <h1>{data.title}</h1>
                <p>사용자 제출 · {data.file_name ?? "텍스트"}</p>
                <pre>{data.content_text}</pre>
              </>
            )}
            {view === "til" && (
              <Til
                mode={cfg.git_publish_mode}
                key={id}
                date={id}
                today={today.local_date}
              />
            )}{" "}
            {view === "history" && (
              <>
                <h1>학습 기록</h1>
                <Filters
                  modes={modes}
                  update={setList}
                  mock={cfg.mock_enabled}
                />
                <History items={list} />
              </>
            )}
            {view === "progress" && <Progress />}
            {view === "search" && <Search />}
            {(view === "library" || view === "roadmap") && (
              <>
                <div className="row title">
                  <h1>개념 지도</h1>
                  <small>
                    {list.filter((c) => c.studied).length}/{list.length} 개념
                    학습
                  </small>
                </div>
                <StarMap list={list} query={query} />
                <input
                  type="search"
                  aria-label="개념 검색"
                  placeholder="개념 이름이나 별칭으로 검색"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                />
                {group(
                  list.filter((c) =>
                    [
                      c.title_ko,
                      c.title_en,
                      c.aliases_json,
                      c.user_aliases_json,
                      c.id,
                    ]
                      .join(" ")
                      .toLowerCase()
                      .includes(query.toLowerCase()),
                  ),
                  "track",
                ).map((g, i, all) => (
                  // one fold per track: open while searching, for tracks
                  // already begun, or the first track when nothing is begun
                  <details
                    key={g.name}
                    className="track"
                    open={
                      !!query ||
                      g.rows.some((c) => c.studied) ||
                      (i === 0 &&
                        !all.some((x) => x.rows.some((c) => c.studied)))
                    }
                  >
                    <summary>
                      <h2>{g.name}</h2>
                      <small>
                        {g.rows.filter((c) => c.studied).length}/{g.rows.length}{" "}
                        학습
                      </small>
                    </summary>
                    <div className="cards">
                      {g.rows.map((c) => (
                        <div className="line" key={c.id}>
                          <div>
                            <a href={"#concept/" + c.id}>{c.title_ko}</a>
                            <br />
                            <small>
                              {c.evidence && (
                                <>
                                  <b className="lv">{c.evidence.level}</b>{" "}
                                  ·{" "}
                                </>
                              )}
                              {c.effective} ·{" "}
                              {c.detail_level === "outline" ? "개요" : "상세"}
                              {c.missing.length > 0 &&
                                " · 먼저 살펴보면 좋아요 — " +
                                  c.missing.join(", ")}
                            </small>
                          </div>
                          <button
                            aria-label={c.title_ko + " 학습 시작"}
                            onClick={() => start(c.id)}
                          >
                            학습 시작
                          </button>
                        </div>
                      ))}
                    </div>
                  </details>
                ))}
                <RoadEdit list={list} refresh={load} />
              </>
            )}
            {view === "concept" && concept && (
              <>
                <div className="row title">
                  <h1>{concept.title_ko}</h1>
                  <span
                    className="level"
                    title="숙련도: 학습 근거로 계산한 단계 (L0–L4)"
                  >
                    숙련도 <b className="lv">{concept.evidence.level}</b>
                    {concept.evidence.needs_review && " · 재검토 필요"}
                  </span>
                </div>
                <button className="primary" onClick={() => start(id)}>
                  학습 시작
                </button>
                <button onClick={() => start(id, "learn", undefined, true)}>
                  아는 개념 확인
                </button>
                <button onClick={() => start(id, "interview")}>
                  면접 시작
                </button>
                <button onClick={() => start(id, "recall")}>떠올리기</button>
                <RoadEdit key={id} c={concept} refresh={load} />
                <Context c={concept} />
                {concept.links.length > 0 && <h3>이어서 볼 개념</h3>}
                {concept.links.map((l: Row) => (
                  <p key={l.kind + l.id + l.source_id} className="link">
                    <small>
                      {l.kind === "related"
                        ? "관련 개념"
                        : l.source_id === id
                          ? "다음 개념"
                          : "선행 개념"}
                    </small>
                    <a href={"#concept/" + l.id}>{l.title_ko}</a>
                  </p>
                ))}
                <h2>누적 노트</h2>
                <EditNote concept={concept} refresh={load} />
                {concept.notes.map((n: Row) => (
                  <details
                    id={n.id}
                    open={
                      n.id ===
                      concept.notes.find((x: Row) => x.status === "accepted")
                        ?.id
                    }
                    key={n.id}
                  >
                    <summary>
                      버전 {n.revision} ·{" "}
                      {
                        (
                          {
                            accepted: "저장됨",
                            rejected: "거절",
                            proposed: "제안",
                          } as Row
                        )[n.status]
                      }{" "}
                      {n.stale ? "재생성 필요" : ""}
                    </summary>
                    <DocumentText text={n.markdown} />
                  </details>
                ))}
                {concept.attempts.length > 0 && <h2>답변 기록</h2>}
                {concept.attempts.map((a: Row) => (
                  <details key={a.id}>
                    <summary>{a.prompt_ko}</summary>
                    <article>{a.answer_text || "건너뜀"}</article>
                    <Result a={a} />
                    <Amend a={a} refresh={load} />
                  </details>
                ))}
                {concept.cards.length > 0 && <h2>복습 카드</h2>}
                {concept.cards.map((c: Row) => (
                  <p key={c.id}>
                    {c.prompt_ko}
                    <br />
                    <button
                      onClick={() =>
                        run(async () => {
                          await api(
                            "reviews/" +
                              c.id +
                              "/" +
                              (c.status === "active" ? "suspend" : "unsuspend"),
                            {
                              reason: "사용자 요청",
                              expected_row_version: c.row_version,
                            },
                          );
                          await load();
                        })
                      }
                    >
                      {c.status === "active" ? "복습 중지" : "복습 재개"}
                    </button>
                    {c.needs_review && "검토 필요 · "}
                    {c.status === "active" ? "복습 예정" : "중지"} ·{" "}
                    {new Date(c.due_at).toLocaleString("ko-KR", {
                      timeZone: cfg.timezone,
                    })}
                  </p>
                ))}
                {concept.til_dates.length > 0 && <h2>학습 일지</h2>}
                {concept.til_dates.map((a: Row) => (
                  <p key={a.local_date}>
                    <a href={"#til/" + a.local_date}>{a.local_date} TIL</a>
                  </p>
                ))}
                {concept.labs.length + concept.artifacts.length > 0 && (
                  <h2>실습과 산출물</h2>
                )}
                {concept.labs.map((a: Row) => (
                  <p key={a.id}>
                    <a href={"#labs/" + a.id}>{a.title}</a> ·{" "}
                    {a.verification === "user_submitted"
                      ? "사용자 제출"
                      : "사용자 보고"}
                  </p>
                ))}
                {concept.artifacts.map((a: Row) => (
                  <p key={a.id}>
                    <a href={"#artifact/" + a.id}>{a.title}</a>
                  </p>
                ))}
                {concept.sessions.length > 0 && (
                  <>
                    <h2>관련 학습</h2>
                    <History items={concept.sessions} />
                  </>
                )}
                {/* sections with nothing yet fold into one quiet line */}
                <Empties
                  names={[
                    !concept.attempts.length && "답변 기록",
                    !concept.cards.length && "복습 카드",
                    !concept.til_dates.length && "학습 일지",
                    !(concept.labs.length + concept.artifacts.length) &&
                      "실습과 산출물",
                    !concept.sessions.length && "관련 학습",
                  ]}
                />
              </>
            )}
            {view === "settings" && (
              <>
                <h1>설정</h1>
                <LogSettings cfg={cfg} refresh={load} />
                <h3>기본 학습 시간</h3>
                <Budget
                  value={cfg.default_time_budget_minutes}
                  change={(n) => save({ default_time_budget_minutes: n })}
                />
                <label>
                  학습 제공자
                  <select
                    disabled={cfg.provider_locked}
                    title={
                      cfg.provider_locked ? "실행 환경에서 지정됨" : undefined
                    }
                    value={cfg.provider}
                    onChange={(e) => save({ provider: e.target.value })}
                  >
                    <option value="offline">오프라인</option>
                    <option value="bridge">Bridge · 직접 가져오기</option>
                    <option disabled value="native">
                      Native · 미검증
                    </option>
                    {cfg.mock_enabled && (
                      <option value="mock">모의(Mock)</option>
                    )}
                  </select>
                </label>
                <h3>Native 연결 전 확인</h3>
                <p>
                  실제 계정은 미검증 상태입니다.{" "}
                  {cfg.native?.mock_verified &&
                    "검증 완료 모의(Mock) 환경입니다."}
                </p>
                <label>
                  <input type="checkbox" /> ChatGPT 설정에서 추가 크레딧 사용과
                  자동 구매를 끌 수 있다면 껐습니다.
                </label>
                <label>
                  <input type="checkbox" /> 개발 에이전트와 튜터가 사용 한도를
                  공유함을 확인했습니다.
                </label>
                <p>
                  일일 호출 기준 {cfg.native?.budget}회 ·{" "}
                  {cfg.native?.automatic_paused
                    ? "자동 호출 중지"
                    : "한도 도달 시 자동 호출 중지"}
                </p>
                <label>
                  시간대
                  <select
                    value={cfg.timezone}
                    onChange={(e) => save({ timezone: e.target.value })}
                  >
                    {[
                      ...new Set([
                        cfg.timezone,
                        "UTC",
                        ...Intl.supportedValuesOf("timeZone"),
                      ]),
                    ].map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </label>
                <label>
                  <input
                    type="checkbox"
                    checked={cfg.self_assessment_prompt}
                    onChange={(e) =>
                      save({ self_assessment_prompt: e.target.checked })
                    }
                  />{" "}
                  자기평가 안내
                </label>
              </>
            )}
            {view === "study" && (
              <>
                <div className="row">
                  <h1>
                    {concept ? (
                      <a href={"#concept/" + concept.id}>{concept.title_ko}</a>
                    ) : (
                      "자유 질문"
                    )}
                  </h1>
                  {active && concept && (
                    <select
                      aria-label="학습 모드"
                      value={data.mode}
                      disabled={streaming || busy}
                      onChange={(e) =>
                        change("change_mode", { mode: e.target.value })
                      }
                    >
                      {Object.entries(modes).map(([k, v]) => (
                        <option
                          key={k}
                          value={k}
                          disabled={
                            k === "practice" && !data.practice_available
                          }
                        >
                          {v}
                        </option>
                      ))}
                    </select>
                  )}
                  {active && (
                    <button
                      disabled={streaming || busy}
                      onClick={() => change("pause")}
                    >
                      일시 중지
                    </button>
                  )}
                  {data.status === "paused" && (
                    <button onClick={() => change("resume")}>이어서</button>
                  )}
                  {finished ? (
                    <button
                      onClick={() =>
                        start(data.primary_concept_id, data.mode, data.id)
                      }
                    >
                      이어서 새 세션
                    </button>
                  ) : (
                    <button
                      disabled={busy || streaming}
                      onClick={() =>
                        run(async () => {
                          await api(path + "/finish", {
                            expected_row_version: data.row_version,
                          });
                          setToast(id);
                          go("today");
                        })
                      }
                    >
                      학습 종료
                    </button>
                  )}
                </div>
                <div className="study">
                  <div className="talk">
                    {data.summary && (
                      <details open>
                        <summary id={data.summary.id}>학습 요약</summary>
                        {!!data.summary.stale && <strong>재생성 필요</strong>}
                        <DocumentText text={data.summary.markdown} />
                      </details>
                    )}
                    {active && data.offer_check && (
                      <button
                        onClick={() => change("change_mode", { mode: "learn" })}
                      >
                        기초 설명 보기
                      </button>
                    )}
                    {active && data.mode === "interview" && (
                      <p>
                        한 문제씩 답변해 주세요. 피드백은 면접을 끝낸 뒤 확인할
                        수 있습니다.
                      </p>
                    )}
                    {active && data.mode === "practice" && (
                      <p>
                        코드와 실행 결과를 붙여넣으세요. 앱에서는 실행하지
                        않습니다.
                      </p>
                    )}
                    {data.messages.map((m: Row) => {
                      const a = data.attempts.find(
                        (x: Row) => x.message_id === m.id,
                      );
                      if (streaming && m.turn_request_id === turn.id)
                        return null;
                      return (
                        <section
                          key={m.id}
                          id={m.id}
                          className={"message " + m.kind + " " + m.role}
                        >
                          <small>
                            {m.intake_item_id
                              ? (m.origin === "bridge_import"
                                  ? "Bridge 가져옴"
                                  : "가져옴") +
                                " · " +
                                (
                                  {
                                    user: "학습자",
                                    assistant: "튜터",
                                    unknown: "화자 미상",
                                  } as Row
                                )[m.role]
                              : m.role === "user"
                                ? "내가 쓴 내용 · 앱"
                                : m.origin === "mock"
                                  ? "모의(Mock)"
                                  : (
                                      {
                                        reference: "학습 자료",
                                        hint: "힌트",
                                        reveal: "기대 답변",
                                        question: "문제",
                                        mode_change: "모드 변경",
                                      } as Row
                                    )[m.kind] || "안내"}
                            {m.status === "incomplete" && " · 미완료"}
                          </small>
                          <article className="prose">
                            {m.kind === "mode_change" ? (
                              modes[m.body]
                            ) : m.kind === "reference" &&
                              m.body.includes("\n\n학습 목표\n") ? (
                              <Material text={m.body} />
                            ) : (
                              <Prose text={m.body} />
                            )}
                          </article>
                          {a && (data.mode !== "interview" || finished) && (
                            <>
                              <Result a={a} />
                              <Amend a={a} refresh={load} />
                              {active && !a.evaluations.length && (
                                <details
                                  open={
                                    cfg.self_assessment_prompt &&
                                    a.evaluation_state === "pending"
                                  }
                                >
                                  <summary>기대 답변과 채점 기준</summary>
                                  <p>{a.expected_answer_ko}</p>
                                  <Checklist attempt={a} refresh={load} />
                                  {mock &&
                                    cfg.native?.mock_verified &&
                                    ["failed", "pending"].includes(
                                      a.evaluation_state,
                                    ) &&
                                    data.mode !== "interview" && (
                                      <button
                                        onClick={() =>
                                          run(async () => {
                                            await api(
                                              "attempts/" + a.id + "/evaluate",
                                              {},
                                            );
                                            await load();
                                          })
                                        }
                                      >
                                        모의 평가 실행
                                      </button>
                                    )}
                                  {a.evaluation_state === "pending" && (
                                    <button
                                      onClick={() =>
                                        run(async () => {
                                          await api(
                                            "attempts/" + a.id + "/decline",
                                            {},
                                          );
                                          await load();
                                        })
                                      }
                                    >
                                      나중에
                                    </button>
                                  )}
                                </details>
                              )}
                            </>
                          )}
                        </section>
                      );
                    })}
                    {!streaming &&
                      mock &&
                      cfg.native?.mock_verified &&
                      (data.mode !== "interview" ||
                        data.status === "completed") && (
                        <Pending
                          key={id}
                          attempts={data.attempts}
                          refresh={load}
                        />
                      )}
                    {streaming && (
                      <section
                        className="message assistant live"
                        ref={(el) => el?.scrollIntoView({ block: "nearest" })}
                      >
                        <small>튜터 답변 중…</small>
                        <article className="prose" aria-live="polite">
                          {live}
                        </article>
                      </section>
                    )}
                    {mock && cfg.native?.automatic_paused && (
                      <label>
                        <input
                          type="checkbox"
                          checked={once}
                          onChange={(e) => setOnce(e.target.checked)}
                        />{" "}
                        자동 호출 중지 · 다음 메시지만 모의 응답 요청
                      </label>
                    )}
                    {turn?.error_code && (
                      <p role="alert">
                        응답이 중간에 끊겼습니다. 입력을 저장했습니다.
                        오프라인으로 계속하거나 Bridge를 이용하세요. ·{" "}
                        {turn.error_code}{" "}
                        {active && (
                          <button
                            onClick={() =>
                              run(async () => {
                                await api(
                                  path + "/turns/" + turn.request_id + "/retry",
                                  { expected_row_version: data.row_version },
                                );
                                await load();
                              })
                            }
                          >
                            다시 시도
                          </button>
                        )}
                      </p>
                    )}
                    {active && (
                      <div className="composer">
                        <textarea
                          aria-label="학습 입력"
                          placeholder="질문이나 내 설명을 적어 보세요"
                          value={draft}
                          maxLength={20000}
                          onChange={(e) => setDraft(e.target.value)}
                        />
                        <div className="row">
                          {concept && (
                            <fieldset disabled={busy || streaming}>
                              <button
                                onClick={() => change("present_question")}
                              >
                                {data.pending
                                  ? "다음 문제로 건너뛰기"
                                  : data.mode === "interview"
                                    ? "다음 면접 질문"
                                    : data.mode === "deep_dive"
                                      ? "다음 탐구 질문"
                                      : "이해도 확인"}
                              </button>
                              {data.pending && (
                                <>
                                  <button onClick={() => change("hint")}>
                                    힌트
                                  </button>
                                  <button onClick={() => change("reveal")}>
                                    정답 보기
                                  </button>
                                  <button
                                    onClick={() => change("disclose_help")}
                                  >
                                    다른 자료를 봤어요
                                  </button>
                                </>
                              )}
                            </fieldset>
                          )}
                          {data.pending && (
                            <label>
                              <input
                                type="checkbox"
                                checked={submit}
                                onChange={(e) => setSubmit(e.target.checked)}
                              />{" "}
                              답변으로 제출
                            </label>
                          )}
                          <button
                            className="primary"
                            disabled={busy || streaming || !draft.trim()}
                            onClick={send}
                          >
                            보내기
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                  <aside className="context" aria-label="학습 정보">
                    {concept && (
                      <>
                        <h2>개념 정보</h2>
                        <Context
                          c={concept}
                          hide={
                            data.mode === "interview" ||
                            (data.mode === "recall" && !data.attempts.length)
                          }
                        />
                      </>
                    )}
                    <h2>세션 도구</h2>
                    {!streaming && (
                      <>
                        {!mock && (
                          <details open={!!data.project}>
                            <summary>
                              {data.project?.name ?? "실습과 산출물"}
                            </summary>
                            {data.project && (
                              <p>
                                {data.project.description_ko}{" "}
                                {data.project.user_role_ko}
                              </p>
                            )}
                            {data.artifacts.map((a: Row) => (
                              <p key={a.id}>
                                <a href={"#artifact/" + a.id}>{a.title}</a>
                              </p>
                            ))}
                            <a href={"#labs/new/" + id}>실습 기록 연결</a>
                            <Attach owner={{ session_id: id }} refresh={load} />
                          </details>
                        )}
                        <details open={data.provider_kind === "bridge"}>
                          <summary>Bridge 및 자료 가져오기</summary>
                          <Intake key={id} study={data} refresh={load} />
                        </details>
                      </>
                    )}
                    <TopicLinks s={data} refresh={load} />
                    {!streaming && (
                      <Remove
                        path={path}
                        name="세션"
                        version={data.row_version}
                        done={() => go("history")}
                      />
                    )}
                  </aside>
                </div>
              </>
            )}
          </>
        )}
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
