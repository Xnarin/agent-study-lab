import { useState, useEffect } from "react";
import { api, type Row } from "./api";
import { values } from "./enums";
const labels = [
  "다시 · 기억 못 함",
  "어려움 · 힘들게 기억함",
  "보통 · 생각한 뒤 기억함",
  "쉬움 · 바로 기억함",
];
export const verdicts: Record<string, string> = {
  incorrect: "미충족",
  partial: "일부 충족",
  correct: "충족",
  unassessed: "판단 어려움",
};
export function Checklist({
  attempt,
  refresh,
}: {
  attempt: Row;
  refresh: () => void;
}) {
  const [error, setError] = useState("");
  return (
    <details>
      <summary>자기평가</summary>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          const data = new FormData(e.currentTarget);
          try {
            await api("attempts/" + attempt.id + "/self-assessment", {
              objectives: attempt.rubric.map((r: Row) => ({
                objective_id: r.objective,
                verdict: data.get(r.objective),
              })),
            });
            refresh();
          } catch (e) {
            setError(String(e));
          }
        }}
      >
        {attempt.rubric.map((r: Row) => (
          <label key={r.objective}>
            {r.expected.join(" · ")}
            <select required name={r.objective} defaultValue="">
              <option value="" disabled>
                선택
              </option>
              {values.verdict.map((v) => (
                <option key={v} value={v}>
                  {verdicts[v]}
                </option>
              ))}
            </select>
          </label>
        ))}
        <button>자기평가 저장</button>
        {error && <p role="alert">{error}</p>}
      </form>
    </details>
  );
}
export function Review({ cap = 100 }: { cap?: number }) {
  const [queue, setQueue] = useState<Row[]>();
  const [text, setText] = useState("");
  const [attempt, setAttempt] = useState<Row>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const c = queue?.[0];
  useEffect(() => {
    api("reviews/due?limit=" + cap)
      .then((r) => setQueue(r.items))
      .catch((e) => setError(String(e)));
  }, [cap]);
  async function send(action: "answer" | "rate", data: Row) {
    if (!c || busy) return;
    setBusy(true);
    setError("");
    try {
      const r = await api("reviews/" + c.id + "/" + action, {
        expected_row_version: c.row_version,
        ...data,
      });
      if (action === "answer") setAttempt(r);
      else {
        setAttempt(undefined);
        setText("");
        setQueue(queue?.slice(1));
      }
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }
  function rate(i: number) {
    if (attempt)
      void send("rate", {
        rating: values.review_rating[i],
        attempt_id: attempt.id,
      });
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (
        attempt &&
        !e.repeat &&
        /^[1-4]$/.test(e.key) &&
        !(e.target instanceof HTMLSelectElement)
      ) {
        e.preventDefault();
        rate(Number(e.key) - 1);
      }
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  return (
    <section className="review">
      <h1>복습</h1>
      {error && <p role="alert">{error}</p>}
      {c ? (
        <>
          <small>남은 카드 {queue?.length}개</small>
          <h2>{c.prompt_ko}</h2>
          {!attempt ? (
            <>
              <textarea
                aria-label="복습 답변"
                maxLength={20000}
                value={text}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={(e) => {
                  if (
                    e.key === "Enter" &&
                    !e.shiftKey &&
                    !e.nativeEvent.isComposing
                  ) {
                    e.preventDefault();
                    if (text.trim()) void send("answer", { answer_text: text });
                  }
                }}
              />
              <button
                className="primary"
                disabled={busy || !text.trim()}
                onClick={() => send("answer", { answer_text: text })}
              >
                답변 제출
              </button>
              <button
                disabled={busy}
                onClick={() => send("answer", { skip: true })}
              >
                건너뛰기
              </button>
            </>
          ) : (
            <>
              <p>{attempt.answer_text || "건너뜀 · 정답 확인"}</p>
              <h3>기대 답변</h3>
              <p>{attempt.expected_answer_ko}</p>
              <ul>
                {attempt.rubric.map((r: Row) => (
                  <li key={r.objective}>{r.expected.join(" · ")}</li>
                ))}
              </ul>
              {attempt.evaluations.length ? (
                <strong>
                  자기평가 · {verdicts[attempt.evaluations.at(-1).verdict]}
                </strong>
              ) : (
                attempt.answer_text && (
                  <Checklist
                    attempt={attempt}
                    refresh={() =>
                      api("attempts/" + attempt.id).then(setAttempt)
                    }
                  />
                )
              )}
              <h3>얼마나 쉽게 떠올렸나요?</h3>
              {labels.map((label, i) => (
                <button disabled={busy} key={label} onClick={() => rate(i)}>
                  {i + 1} {label}
                </button>
              ))}
            </>
          )}
        </>
      ) : (
        queue && (
          <p>
            이번 복습을 마쳤어요. <a href="#today">오늘의 학습</a>
          </p>
        )
      )}
    </section>
  );
}
