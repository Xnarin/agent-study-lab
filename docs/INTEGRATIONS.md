# Integrations, automation and cost

## A. ChatGPT plan provider (parallel verification, not gate)
Official Sign in with ChatGPT plan usage for eligible local personal/open-source tools is the target. It does not grant the app existing chat history, memory or tools, or an API key. Use the current official registration, PKCE/loopback, token validation and scope flow; do not scrape ChatGPT web or steal/reuse cookies. Check exact eligibility, required permission and current supported models during implementation. Implement according to official docs rather than hardcoded guessed endpoints/parameters.

Official references (checked 2026-12-16):
- https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations
- https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits

Preview limits change. Verify supported Responses streaming request fields and final event; do not assume built-in tools, server-side conversations, file search or structured output. Persist dialogue locally; use stateless requests when required. Use current approved client/host registration and token refresh; never store secrets in repo/frontend/DB. User performs actual consent; scope missing, 401/403, 429 quota, incomplete stream handled separately. A successful login is not proof of inference entitlement.

**Shared allowance:** eligible external usage can share Work/Codex allowance, and applicable credits can be consumed if permitted. Development agent and tutor may compete for quota. Before enabling, user checks app allowance/credit permissions in ChatGPT and disables extra credit use or auto-purchase if available. App never initiates purchase, reset or paid API fallback; cannot guarantee account-level zero charges without checking user controls. Offer app-level soft call budget and show real availability/errors, never invent remaining quota. Prefer concise context and single call per turn. Mock tests use no allowance. No account access/credential tests performed in this design phase.

Verification checklist: (1) sign in and correct scope, (2) actual available model list, (3) completed simple streamed reply, (4) valid typed evaluation or safe ungraded fallback, (5) renew/restart, disconnect, (6) simulate quota/stream interruption without data loss, (7) 10 representative manual-vs-AI grading cases (see tests). Record observed results; use Bridge until actual provider passes. OAuth spike runs alongside first slice; no failure blocks app implementation.

Bridge: generate session prompt, existing ChatGPT study, one export intake, validated provenance. No automatic browser manipulation, no promise of access to same conversation. If ChatGPT itself unavailable, Offline fixed review/notes and saved answers; no fake adapted feedback. Mock for tests only. Local LLM optional after hardware/quality validation, not default.

## B. TIL, Git and Velog
**Daily close:** 22:30 Asia/Seoul proposed default (configurable) or `오늘 마치기`. If no eligible meaningful content, no empty post. Group same-day records, distinguish independent answers, corrected points, notes and real lab evidence. Use model once per day/revision when available; otherwise deterministic Markdown from saved facts/notes, `템플릿 초안` status. No generated numbers, unrun tests, unverified reading or misleading claims. Exclude private transcripts, ratings, personal info, hidden records and secrets. Do not describe AI-written text as user achievement. Maintain evidence IDs privately and revisions. Same-date additional sessions create updated draft, not duplicate file. Later revisions respect user edits; no auto overwrite conflict. TIL is not required for learning completion.

Template:
```
# YYYY-MM-DD TIL | topic
## 다룬 개념
## 헷갈렸던 부분과 교정
## 직접 적용한 내용 (있을 때만, 실제 증거)
## 다음에 확인할 것
## 참고 자료 (확인 여부 명시)
```
No manual TIL writing required. Optional edits or deeper weekly technical articles are user choice, not mandated. Velog title/tags/body derived from same Markdown; copy button in TIL view. No official stable write API confirmed here; automatic publishing deferred until policy/auth and actual approved test verified. Never use hidden cookies or unauthorized scraping. Manual Velog post remains supported even if Git unavailable.

**Git CLI:** use existing Git credentials, dedicated user-selected learning-log working copy (not application repo). Suggested `til/YYYY/MM/YYYY-MM-DD.md`; selected labs optional later. No PAT/REST contents API or generalized outbox. Modes: LOCAL_ONLY default, PRIVATE_AUTO explicitly enabled; public publication only user-reviewed manual action. Require repo/branch/path allowlist, no symlinks or traversal, check configured remote and branch before each auto push. Check privacy via reliable metadata (e.g. user-authorized `gh repo view ... --json visibility` if installed); Git remote alone does not establish visibility. If cannot confirm private, block auto push and leave local file. Recheck each run; never presume remote is private. No credential prompts from background subprocess; timeout and report.

Safe steps: acquire local lock; validate generated file path and current revision hash; detect existing uncommitted/staged user edits (if any, stop and report, do not stage or overwrite); write atomically; check secret/evidence policy; stage only expected path; verify staged diff names; commit only those files with stable date/revision message; push explicit remote and branch (no force). If existing generated file changed manually, preserve and offer diff. If remote diverged, stop, show conflict, no automatic merge/rebase/reset; user resolves. Handle no changes as success only when remote confirmation or explicit local-only status is known. Store commit SHA and verify pushed commit reachable from remote tip via safe fetch/check; uncertain result remains pending, reconcile before retry. Do not duplicate commit for same content after restart. A successful commit is not a successful push. Avoid including any database, env, logs, credentials or raw transcripts. Secret scanning is best effort, not a guarantee; user controls review/scope. Actual publication test only with user's designated test repo approval.

**Scheduler:** local in-process job or startup catch-up, no guarantee when app/PC off. Determine unfinished eligible dates at startup from records and statuses; generate once by input hash. If model limit reached, local draft works; if Git fails, keep file and mark status `local_saved / commit_ready / committed / pushed / blocked / conflict / unknown`. Retrying checks same revision/remote and user's policy again. No infinite retries. Optional Windows Task Scheduler integration later only if wanted and tested. Closing study session is always independent of publishing.

References: https://git-scm.com/docs/git-add ; https://git-scm.com/docs/git-push ; https://cli.github.com/manual/gh_repo_view ; https://www.sqlite.org/fts5.html ; https://github.com/open-spaced-repetition/py-fsrs . Pin versions and verify real behavior during implementation.
