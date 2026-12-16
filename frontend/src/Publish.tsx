import { useState } from "react";
import { api, type Row } from "./api";

export function LogSettings({
  cfg,
  refresh,
}: {
  cfg: Row;
  refresh: () => Promise<void>;
}) {
  const [status, set] = useState(""),
    [busy, B] = useState(false);
  async function submit(form: HTMLFormElement, verify: boolean) {
    const body: Row = Object.fromEntries(new FormData(form));
    for (const k in body) if (!body[k]) body[k] = null;
    B(true);
    try {
      await api("settings", body, "PATCH");
      await refresh();
      if (verify) {
        const r = await api("settings/git/verify", {});
        set(
          r.visibility === "PRIVATE"
            ? "비공개 저장소 확인 완료"
            : "자동 push 차단됨 · " + r.reason,
        );
      } else set("일지 설정을 저장했습니다.");
    } catch (e) {
      set(String(e));
    } finally {
      B(false);
    }
  }
  return (
    <details className="entry">
      <summary>하루 마감과 Git 설정</summary>
      <form
        className="journal"
        onSubmit={(e) => {
          e.preventDefault();
          submit(
            e.currentTarget,
            (e.nativeEvent as SubmitEvent).submitter?.id === "verify",
          );
        }}
      >
        <label>
          마감 시각
          <input
            type="time"
            name="daily_close_time"
            required
            defaultValue={cfg.daily_close_time}
          />
        </label>
        <label>
          일지 저장 폴더
          <input
            name="til_folder"
            defaultValue={cfg.til_folder}
            placeholder="기존 폴더의 전체 경로"
          />
        </label>
        <p>
          폴더를 지정하지 않으면 앱에만 저장합니다. 파일은 til/연도/월/날짜.md에
          저장됩니다.
        </p>
        <label>
          Git 작업 폴더
          <input
            name="git_working_copy"
            defaultValue={cfg.git_working_copy}
            placeholder="전용 학습 저장소의 전체 경로"
          />
        </label>
        <label>
          원격 주소
          <input
            name="git_remote"
            defaultValue={cfg.git_remote}
            placeholder="인증 정보를 제외한 저장소 URL"
          />
        </label>
        <label>
          브랜치
          <input name="git_branch" defaultValue={cfg.git_branch} />
        </label>
        <label>
          발행 방식
          <select name="git_publish_mode" defaultValue={cfg.git_publish_mode}>
            <option value="local_only">로컬 전용 · 직접 커밋</option>
            <option value="private_auto">
              비공개 자동 · 확정 시 커밋과 push
            </option>
          </select>
        </label>
        <button disabled={busy}>일지 설정 저장</button>
        <button disabled={busy} id="verify">
          저장 후 검증
        </button>
        <p role="status">{status}</p>
      </form>
    </details>
  );
}
export const labels: Row = {
  written: "파일 저장 완료",
  committed: "커밋 완료",
  pushed: "원격 반영 확인",
  pending: "처리 중",
  failed: "실패",
  blocked: "차단",
  unknown: "원격 확인 필요",
  conflict: "충돌",
};
export function Publish({
  v,
  path,
  disabled,
  refresh,
  mode,
}: {
  v: Row;
  path: string;
  disabled: boolean;
  mode: string;
  refresh: () => Promise<void>;
}) {
  const [error, E] = useState(""),
    [busy, B] = useState(false),
    [preview, P] = useState(false);
  const unknown = v.publications.some((r: Row) => r.status === "unknown");
  async function send(channel: string, reconcile = false) {
    B(true);
    E("");
    try {
      await api(path + (reconcile ? "/reconcile" : "/publish"), {
        revision: v.revision,
        channel,
      });
      await refresh();
      P(false);
    } catch (e) {
      E(String(e));
    } finally {
      B(false);
    }
  }
  return (
    <section>
      <h3>저장 및 발행</h3>
      <p>
        대상 폴더와 발행 방식은 <a href="#settings">설정</a>에서 지정합니다.
      </p>
      {v.publications.map((r: Row) => (
        <div key={r.id}>
          <b>
            {r.channel === "git" ? "Git" : "로컬 파일"} · {labels[r.status]}
          </b>
          <p>
            {r.target_path} {r.local_commit_sha?.slice(0, 8)}
          </p>
          {r.last_error && <pre role="alert">{r.last_error}</pre>}
        </div>
      ))}
      {error && <p role="alert">{error}</p>}
      <button disabled={busy || disabled} onClick={() => send("local_file")}>
        파일 저장
      </button>
      {unknown ? (
        <button disabled={busy} onClick={() => send("git", true)}>
          원격 상태 확인
        </button>
      ) : (
        <button disabled={busy || disabled} onClick={() => send("git")}>
          {mode === "private_auto" ? "비공개 발행 재시도" : "커밋"}
        </button>
      )}
      <button disabled={disabled} onClick={() => P(!preview)}>
        공개용 미리보기
      </button>
      {preview && (
        <>
          <pre>{v.markdown}</pre>
          <p>
            설정한 일지 폴더에 Markdown만 저장합니다. 게시할 사이트에 직접
            올리세요.
          </p>
          <button
            disabled={busy || disabled}
            onClick={() => send("local_file")}
          >
            공개 발행
          </button>
        </>
      )}
    </section>
  );
}
