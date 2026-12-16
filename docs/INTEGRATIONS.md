# Integrations

> v4.1 · 2026-12-16 · Normative · Owns: Native (ChatGPT plan) verification track, Git publishing procedure, Velog export/verification, daily close scheduling, cost safeguards.
> Every external fact here is unverified until recorded in `ASSUMPTIONS.md` with evidence.

## 1. Native: ChatGPT plan integration (independent track)

### 1.1 Goal and constraints
Use the official "Sign in with ChatGPT" plan usage for a local personal tool, if the user's account is eligible. It gives no access to existing ChatGPT history, memory or tools and is not an API key. Never scrape ChatGPT web or reuse browser cookies. Endpoints, parameters, scopes and models come from the official documentation at implementation time, not from this file.

Official references (links checked by the v4 author on 2026-12-16; not re-read for v4.1):
- https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations
- https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits

- **R-INT-01** · MUST · A0 · F24 — The Native track runs in parallel with A0/A1 on its own branch or ExecPlan. Its failure or delay changes no phase exit; Bridge and Offline remain the working paths.
- **R-INT-02** · MUST · A1 · F24 — Native code lives only in `providers/native` and the auth adapter, behind the provider interface; learning logic never depends on it.

### 1.2 Cost and shared allowance
Plan usage may share the allowance with Codex/development work, and credits may be consumed if the account allows it (U-NAT-05).
- **R-INT-03** · MUST · A1 · F24 — Before enabling Native the app shows a checklist the user confirms: extra-credit use or auto-purchase is disabled in their ChatGPT settings if such a control exists; development agents and the tutor share limits. The app never initiates purchase, reset or paid API fallback.
- **R-INT-04** · SHOULD · A1 · F24 — An app-level soft budget (calls per day, default 200) pauses automatic Native calls with a notice; the user can continue explicitly. Remaining provider quota is never estimated.

### 1.3 Verification checklist (run with the user's consent on their own account)
Record date, account plan type (no identifiers), model IDs observed, raw results and pass/fail in `ASSUMPTIONS.md`.
1. Sign-in completes with the expected scope; token stored only in the OS credential store.
2. The model list actually returned by the service.
3. One streamed `turn` completes with a final event (or non-streaming completion if streaming is unsupported).
4. One `evaluate` call returns valid JSON per `AI_TUTOR.md` §5.2 or fails safely into `pending`.
5. Token refresh after restart; disconnect removes credentials.
6. Simulated quota and interrupted stream lose no learner input.
7. Grading evaluation set (`evals/grading/`) meets R-AI-13, using reviewed labels.

- **R-INT-05** · MUST · A1 · F24 — `native_verified` becomes true only when checks 1–6 pass; check 7 controls whether model verdicts count (R-AI-13). If the checks fail, Native stays disabled with the observed reason, the UI stays Bridge-first, and the track is retried only when the official documentation or the account changes. There is no deadline.

## 2. Git publishing (B)

### 2.1 Setup
The user chooses a dedicated local working copy (not this application's repository), its remote and branch, and a path pattern (default `til/YYYY/MM/YYYY-MM-DD.md`). Existing Git credentials are used; the app never asks for or stores a token for Git.

### 2.2 Modes
- `local_only` (default): write the file; `커밋` (`POST /api/til/{local_date}/publish`, channel `git`) runs §2.3 steps 1–7 and stops at `committed`; never push.
- `private_auto` (opt-in): after an accepted revision, write, commit and push automatically if every check in §2.3 passes.
- Public publishing (R-GIT-04): `공개 발행` after preview, per revision, writes a public-safe Markdown export (channel `local_file`, user-chosen path) for the user to post themselves; the app never pushes to a remote that is not verified private, and never automatically.

### 2.3 Safety procedure (every publish)
- **R-INT-06** · MUST · B · F20 — Steps, in order; any failure stops with `blocked`/`conflict`/`failed` and keeps the local file:
  1. acquire an in-process lock for the working copy;
  2. verify the working copy path is the configured one, is a Git repository, has the configured branch checked out and the configured remote URL;
  3. verify the target path is inside the allowlisted folder, has no `..`, and no symlink on the path;
  4. `git status --porcelain`: if anything is modified or staged outside the target path, stop (`blocked`, list the files); if the target file differs from the last generated content, stop (`conflict`, offer diff);
  5. run the pre-publish content check (R-LRN-21) on the Markdown;
  6. write the file atomically; `git add -- <target path>` only; verify `git diff --cached --name-only` equals exactly the target path;
  7. `git commit -m "til: YYYY-MM-DD r<revision>"` (skip with success if the content is unchanged and already committed);
  8. for `private_auto` only: verify visibility (§2.4); `git fetch <remote> <branch>`; if the remote is not an ancestor of HEAD, stop (`conflict`); `git push <remote> HEAD:<branch>` with no force flag;
  9. verify the remote branch contains the commit; otherwise `unknown` and reconcile before any retry.
- **R-INT-07** · MUST · B · F20 — Never: `git add -A`/`.`, `--force`, `reset --hard`, automatic merge/rebase, credential prompts (set `GIT_TERMINAL_PROMPT=0`, timeout 60 s), committing DB files, logs, `.env`, credentials or raw transcripts.

### 2.4 Visibility check
- **R-INT-08** · MUST · B · F20 — Before each automatic push, confirm the remote repository is private through reliable metadata, e.g. `gh repo view <owner/repo> --json visibility` when `gh` is installed and authenticated (U-GIT-01). A remote URL alone proves nothing. Unknown → `blocked` with `비공개 여부를 확인할 수 없어 자동 push를 막았습니다`.

### 2.5 Real test
A real push test runs only against a test repository the user names and approves (AT-41). Automated tests use temporary local bare repositories.

## 3. Velog
- **R-INT-09** · MUST · B · F22 — Velog support is draft + export: title, tags and body from the TIL Markdown; copy buttons and `.md` download. Works without Git.
- **R-INT-10** · MUST · C · F22 — Automatic posting is considered only after a separate verification finds an official, stable write method and policy permission (U-VEL-01), and the user opts in. Hidden cookies, scraping and browser automation are not allowed.

## 4. Daily close scheduling (B)
- **R-INT-11** · MUST · B · F23 — An in-process timer triggers close at `daily_close_time` while the app runs. At startup, every past local date with eligible evidence and no `daily_closes` row is closed with trigger `catch_up`. The app never claims a scheduled run happened while it was off.
- **R-INT-12** · MUST · B · F23 — Close prepares the TIL (reuse by input hash), writes the local file if `til_folder` is set, and publishes per mode. Each step's failure is recorded on `publications`; retries are user-triggered and bounded (`ARCHITECTURE.md` §5). Finishing a study session never depends on publishing.
- Windows Task Scheduler integration is not planned; it would need a spec change.

References: https://git-scm.com/docs/git-add ; https://git-scm.com/docs/git-push ; https://cli.github.com/manual/gh_repo_view ; https://github.com/open-spaced-repetition/py-fsrs ; https://www.sqlite.org/fts5.html .
