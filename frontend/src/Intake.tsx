import { useEffect, useState } from "react";
import { api, all, go, type Row } from "./api";
const names: Row = {
  bridge_result: "Bridge 결과",
  chat_text: "대화 원문",
  note: "내 메모",
  link: "링크",
};
export function Intake({
  study,
  refresh,
}: {
  study?: Row;
  refresh?: () => Promise<void>;
}) {
  const [packet, setPacket] = useState<Row>();
  const [draft, setDraft] = useState<Row>();
  const [kind, setKind] = useState(study ? "bridge_result" : "chat_text");
  const [payload, setPayload] = useState("");
  const [error, setError] = useState("");
  const [items, setItems] = useState<Row[]>([]);
  const [assistance, setHelp] = useState<Row>({});
  const [roles, setRoles] = useState<Row>({});
  const [busy, setBusy] = useState(false);
  async function run(fn: () => Promise<void>) {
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
  function choose(r?: Row) {
    setDraft(r);
    setRoles({});
    setHelp({});
    if (r) {
      setKind(r.kind);
      setPayload(r.raw_payload);
    }
  }
  useEffect(() => {
    if (!study)
      all("intake")
        .then(setItems)
        .catch((e) => setError(String(e)));
  }, [draft, study]);
  async function commit(finish_session = false) {
    if (!draft) return;
    const sid = draft.bridge_packet_id
      ? (await api("bridge/packets/" + draft.bridge_packet_id)).session_id
      : study?.id;
    const s = sid
      ? await api("sessions/" + sid + "?include_mock=true")
      : undefined;
    const r = await api("intake/" + draft.id + "/commit", {
      roles,
      assistance,
      session_id: sid,
      expected_row_version: s?.row_version,
      finish_session,
    });
    choose();
    setPayload("");
    if (r.session_id === study?.id && refresh) await refresh();
    else if (r.session_id) go("study/" + r.session_id);
    else if (r.source_id) go("source/" + r.source_id);
  }
  const preview = draft?.preview;
  return (
    <div className="intake">
      {study && (
        <>
          <button
            onClick={() =>
              run(async () =>
                setPacket(
                  await api("bridge/packets", { session_id: study.id }),
                ),
              )
            }
          >
            ChatGPT에서 공부
          </button>
          {packet && (
            <>
              <p>
                아래 내용을 ChatGPT에 붙여넣고, 학습을 마치면 결과 JSON을
                가져오세요.
              </p>
              <textarea
                readOnly
                aria-label="Bridge 패킷"
                value={packet.packet_text}
              />
              <button
                onClick={() =>
                  run(() => navigator.clipboard.writeText(packet.packet_text))
                }
              >
                복사
              </button>
            </>
          )}
        </>
      )}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          run(async () =>
            choose(
              await api("intake/preview", {
                kind,
                payload,
                bridge_packet_id:
                  kind === "bridge_result" ? packet?.id : undefined,
              }),
            ),
          );
        }}
      >
        <label>
          자료 종류
          <select
            value={kind}
            onChange={(e) => {
              choose();
              setKind(e.target.value);
            }}
          >
            {Object.keys(names).map((k) => (
              <option key={k} value={k}>
                {names[k]}
              </option>
            ))}
          </select>
        </label>
        <textarea
          aria-label="가져올 내용"
          placeholder="원문 또는 링크 붙여넣기"
          required
          value={payload}
          onChange={(e) => {
            setPayload(e.target.value);
            choose();
          }}
        />
        <button disabled={busy}>미리보기</button>
      </form>
      {error && <p role="alert">{error}</p>}
      {draft && (
        <section className="focus">
          <h3>저장 전 확인</h3>
          {draft.error ? (
            <p role="alert">{draft.error}</p>
          ) : (
            <>
              {preview.source?.url}
              {preview.messages.map((m: Row, i: number) => (
                <article key={i}>
                  <strong>
                    {
                      (
                        {
                          user: "학습자",
                          assistant: "튜터",
                          unknown: "화자 미상",
                        } as Row
                      )[m.role]
                    }
                  </strong>
                  {m.role === "unknown" && !draft.bridge_packet_id && (
                    <select
                      aria-label="화자"
                      value={roles[i] || "unknown"}
                      onChange={(e) =>
                        setRoles({ ...roles, [i]: e.target.value })
                      }
                    >
                      <option value="unknown">화자 미상</option>
                      <option value="user">학습자</option>
                      <option value="assistant">튜터</option>
                    </select>
                  )}
                  <p>{m.text}</p>
                </article>
              ))}
              {preview.attempts.map((a: Row, i: number) => (
                <div key={i}>
                  <b>{a.answer_text}</b>
                  <label>
                    도움 여부 · 가져온 값 {a.reported}
                    <select
                      value={assistance[i] || "unknown"}
                      onChange={(e) =>
                        setHelp({ ...assistance, [i]: e.target.value })
                      }
                    >
                      <option value="unknown">미확인</option>
                      <option value="none">없음</option>
                      <option value="hint">힌트</option>
                      <option value="answer_seen">정답 확인</option>
                    </select>
                  </label>
                  {a.evaluation && (
                    <p>
                      Bridge 평가 후보 · 검토 필요{" "}
                      {a.evaluation.objectives
                        .map((o: Row) => o.objective_id + " " + o.verdict)
                        .join(", ")}
                    </p>
                  )}
                </div>
              ))}
              <p>
                {preview.summary} {preview.omissions}
              </p>
              {preview.warnings.map((x: string, i: number) => (
                <p key={i}>{x}</p>
              ))}
              <button
                className="primary"
                disabled={busy}
                onClick={() => run(() => commit())}
              >
                가져오기
              </button>
              {(study || draft.bridge_packet_id) && (
                <button onClick={() => run(() => commit(true))}>
                  가져오고 학습 종료
                </button>
              )}
            </>
          )}
          <button
            onClick={() =>
              run(async () => {
                await api("intake/" + draft.id + "/discard", {});
                choose();
              })
            }
          >
            초안 폐기
          </button>
        </section>
      )}
      {!study && (
        <>
          <h2>초안과 최근 기록</h2>
          {items.map((i) => (
            <div className="line" key={i.id}>
              {names[i.kind]} · {i.raw_payload.slice(0, 36)}
              {i.status === "draft" ? (
                <button onClick={() => choose(i)}>초안 열기</button>
              ) : (
                <a
                  href={
                    i.session_id
                      ? "#study/" + i.session_id
                      : "#source/" + i.preview.result.source_id
                  }
                >
                  기록 열기
                </a>
              )}
            </div>
          ))}
        </>
      )}
    </div>
  );
}
