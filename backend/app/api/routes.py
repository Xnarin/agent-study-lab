from fastapi import BackgroundTasks, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse

from backend.app.services import base
from backend.app.services import sessions as s


def install(app):
    @app.exception_handler(base.Problem)
    @app.exception_handler(RequestValidationError)
    async def error(request: Request, exc):
        if not isinstance(exc, base.Problem):
            exc = base.Problem("invalid_input", 422)
        data = dict(
            code=exc.code,
            message={
                "stale_version": "기록이 변경됐어요. 다시 열어 주세요.",
                "invalid_input": "입력을 확인해 주세요.",
            }.get(exc.code, "요청을 처리할 수 없습니다."),
            retryable=exc.status >= 500,
            request_id=getattr(request.state, "rid", None),
        )
        if exc.current:
            data["current"] = exc.current
        return JSONResponse(data, exc.status)

    @app.post("/api/sessions")
    def create(body: dict):
        return base.mutate("session_create", None, body, s.create)

    path = "/api/sessions/{session_id}"

    @app.get(path)
    def get(session_id: str, include_mock: bool = False):
        return s.snapshot(session_id, include_mock)

    @app.post(path + "/actions")
    def action(session_id: str, body: dict):
        return s.action(session_id, body)

    @app.post(path + "/turns", status_code=202)
    def turn(session_id: str, body: dict, tasks: BackgroundTasks):
        return s.submit(session_id, body, tasks)

    turns = path + "/turns/{request_id}"

    @app.get(turns)
    def status(session_id: str, request_id: str, include_mock: bool = False):
        return s.status(session_id, request_id, include_mock)

    @app.get(turns + "/stream")
    def stream(session_id: str, request_id: str, include_mock: bool = False):
        s.status(session_id, request_id, include_mock)
        return StreamingResponse(
            s.events(session_id, request_id, include_mock),
            media_type="text/event-stream",
        )

    @app.post(turns + "/retry", status_code=202)
    def retry(session_id: str, request_id: str, body: dict, tasks: BackgroundTasks):
        return s.submit(session_id, body, tasks, request_id)

    from backend.app.services import assessment

    @app.get("/api/attempts/{attempt_id}")
    def attempt(attempt_id: str, include_mock: bool = False):
        return assessment.get(attempt_id, include_mock)

    @app.post("/api/attempts/{attempt_id}/self-assessment")
    def assess(attempt_id: str, body: dict):
        return assessment.assess(attempt_id, body)

    @app.post("/api/attempts/{attempt_id}/decline")
    def decline(attempt_id: str):
        return assessment.decline(attempt_id)

    from backend.app.services import notes

    @app.post(path + "/finish")
    def finish(session_id: str, body: dict):
        return notes.finish(session_id, body)

    @app.get("/api/notes/concepts/{concept_id}")
    def note(concept_id: str):
        return notes.notes(concept_id)

    from backend.app.services import reviews

    @app.get("/api/reviews/due")
    def due(cursor: int = 0, limit: int = 50):
        return reviews.due(cursor, limit)

    @app.post("/api/reviews/{card_id}/answer")
    def answer(card_id: str, body: dict):
        return reviews.answer(card_id, body)

    @app.post("/api/reviews/{card_id}/rate")
    def rate(card_id: str, body: dict):
        return reviews.rate(card_id, body)

    from backend.app.services import views

    @app.get("/api/today")
    def today(budget: int | None = None):
        return views.today(budget)

    @app.get("/api/settings")
    def settings():
        return views.settings()

    @app.patch("/api/settings")
    def patch(body: dict):
        return views.settings(body)

    @app.get("/api/providers")
    def providers():
        return views.providers()

    @app.get("/api/concepts")
    def concepts(
        cursor: int = 0,
        limit: int = 50,
        track: str = "",
        q: str = "",
        include: str = "",
    ):
        return views.concepts(cursor, limit, track, q, include)

    @app.get("/api/concepts/{concept_id}")
    def concept(concept_id: str):
        return views.concept(concept_id)

    @app.get("/api/sources/{source_id}")
    def source(source_id: str):
        return views.source(source_id)

    @app.get("/api/sessions")
    def history(
        cursor: int = 0,
        limit: int = 50,
        include_mock: bool = False,
        mode: str = "",
        concept_id: str | None = None,
        start: str = Query("", alias="from"),
        to: str = "",
    ):
        return views.sessions(cursor, limit, include_mock, concept_id, mode, start, to)

    from backend.app.services import intake

    @app.post("/api/bridge/packets")
    def packet(body: dict):
        return intake.packet(body)

    @app.get("/api/bridge/packets/{packet_id}")
    def packet_detail(packet_id: str):
        return intake.get_packet(packet_id)

    @app.post("/api/intake/preview")
    def preview(body: dict):
        return intake.preview(body)

    @app.get("/api/intake")
    def drafts(cursor: int = 0, limit: int = 50):
        return intake.items(cursor, limit)

    @app.post("/api/intake/{intake_id}/commit")
    def commit(intake_id: str, body: dict):
        return intake.commit(intake_id, body)

    @app.post("/api/intake/{intake_id}/discard")
    def discard(intake_id: str):
        return intake.discard(intake_id)

    @app.post("/api/sources")
    def add_source(body: dict):
        return intake.new_source(body)

    from backend.app.services import changes

    @app.post("/api/attempts/{attempt_id}/corrections")
    def correct(attempt_id: str, body: dict):
        return changes.correct(attempt_id, body)

    @app.delete("/api/attempts/{attempt_id}")
    def delete_attempt(attempt_id: str, confirm: bool = False):
        return changes.remove("attempt", attempt_id, confirm)

    @app.delete(path)
    def delete_session(
        session_id: str, expected_row_version: int, confirm: bool = False
    ):
        return changes.remove("session", session_id, confirm, expected_row_version)

    @app.delete("/api/sources/{source_id}")
    def delete_source(source_id: str, confirm: bool = False):
        return changes.remove("source", source_id, confirm)

    @app.patch("/api/sources/{source_id}")
    def patch_source(source_id: str, body: dict):
        return changes.change_source(source_id, body)

    note_path = "/api/notes/concepts/{concept_id}"

    @app.patch(note_path)
    def patch_note(concept_id: str, body: dict):
        return changes.edit(concept_id, body)

    @app.post(note_path + "/revisions/{revision}/accept")
    def accept(concept_id: str, revision: int):
        return changes.decide(concept_id, revision, True)

    @app.post(note_path + "/revisions/{revision}/reject")
    def reject(concept_id: str, revision: int):
        return changes.decide(concept_id, revision, False)

    from backend.app.services import library

    @app.post("/api/concepts")
    def add_concept(body: dict):
        return library.create(body)

    @app.patch("/api/concepts/{concept_id}")
    def patch_concept(concept_id: str, body: dict):
        return library.concept_update(concept_id, body)

    @app.post("/api/concepts/{concept_id}/objectives")
    def add_objective(concept_id: str, body: dict):
        return library.objective(concept_id, body)

    @app.put(path + "/concepts/{concept_id}")
    def link(session_id: str, concept_id: str, expected_row_version: int):
        return library.link(session_id, concept_id, expected_row_version, False)

    @app.delete(path + "/concepts/{concept_id}")
    def unlink(session_id: str, concept_id: str, expected_row_version: int):
        return library.link(session_id, concept_id, expected_row_version, True)

    @app.post("/api/reviews/{card_id}/suspend")
    def suspend(card_id: str, body: dict):
        return library.suspend(card_id, body, True)

    @app.post("/api/reviews/{card_id}/unsuspend")
    def unsuspend(card_id: str, body: dict):
        return library.suspend(card_id, body, False)

    @app.post("/api/questions/{question_id}/card")
    def add_card(question_id: str):
        return library.add_card(question_id)

    @app.get("/api/search")
    def search(q: str = "", types: str = "", cursor: int = 0, limit: int = 50):
        return library.search(q, types, cursor, limit)

    @app.get("/api/progress")
    def progress():
        return library.progress()

    from backend.app.services import gate

    app.get("/api/models")(gate.models)
    app.get("/api/auth/native/status")(gate.status)
    app.get("/api/auth/native/callback")(gate.unavailable)
    app.post("/api/auth/native/start")(gate.unavailable)
    app.post("/api/auth/native/disconnect")(gate.unavailable)

    @app.post("/api/attempts/{attempt_id}/evaluate")
    def evaluate(attempt_id: str, body: dict):
        return gate.evaluate(body, attempt_id)

    @app.post("/api/evaluations/run-pending")
    def batch(body: dict):
        return gate.evaluate(body)

    from backend.app.services import labs

    @app.get("/api/practice")
    def practices(kind: str = "", cursor: int = 0, limit: int = 50):
        return labs.listing(False, kind, cursor, limit)

    @app.post("/api/practice")
    def practice(body: dict):
        return labs.practice(body)

    @app.patch("/api/practice/{practice_id}")
    def update_practice(practice_id: str, body: dict):
        return labs.practice(body, practice_id)

    @app.delete("/api/practice/{practice_id}")
    def remove_practice(practice_id: str, confirm: bool = False):
        return labs.remove(practice_id, confirm)

    @app.get("/api/projects")
    def projects(cursor: int = 0, limit: int = 50):
        return labs.listing(True, "", cursor, limit)

    @app.post("/api/projects")
    def project(body: dict):
        return labs.project(body)

    @app.patch("/api/projects/{project_id}")
    def update_project(project_id: str, body: dict):
        return labs.project(body, project_id)

    @app.post("/api/questions")
    def question(body: dict):
        return labs.question(body)

    @app.get("/api/artifacts/{artifact_id}")
    def artifact(artifact_id: str):
        return labs.get_artifact(artifact_id)

    @app.post("/api/artifacts")
    async def upload(request: Request):
        import json
        from email.parser import BytesParser
        from email.policy import default

        from starlette.concurrency import run_in_threadpool

        content = request.headers.get("content-type", "")
        raw = bytearray()
        async for chunk in request.stream():
            base.valid(len(raw) + len(chunk) <= labs.MAX + 16384)
            raw.extend(chunk)
        try:
            if content.startswith("application/json"):
                body = json.loads(raw)
                base.valid(isinstance(body, dict))
                return await run_in_threadpool(labs.artifact, body)
            base.valid(content.startswith("multipart/form-data"))
            message = BytesParser(policy=default).parsebytes(
                b"Content-Type: " + content.encode() + b"\r\n\r\n" + raw
            )
            data: dict = {}
            filename = None
            for part in message.iter_parts():
                key = part.get_param("name", header="content-disposition")
                base.valid(
                    part.get_content_disposition() == "form-data"
                    and not part.is_multipart()
                    and "Content-Transfer-Encoding" not in part
                )
                if key == "file":
                    filename = part.get_filename()
                    base.valid(
                        filename
                        and part.get_content_type()
                        not in ("inode/symlink", "application/symlink")
                    )
                    key = "content_text"
                else:
                    base.valid(not part.get_filename() and key != "content_text")
                base.valid(key not in data)
                payload = part.get_payload(decode=True)
                if not isinstance(payload, bytes):
                    raise ValueError
                data[key] = payload.decode("utf8")
            base.valid(filename and not message.defects)
            if "include_in_export" in data:
                base.valid(data["include_in_export"] in ("true", "false"))
                data["include_in_export"] = data["include_in_export"] == "true"
            return await run_in_threadpool(labs.artifact, data, filename)
        except ValueError, UnicodeError, AttributeError, TypeError:
            base.valid(False)

    from backend.app.services import publish, til

    @app.get("/api/til")
    def library_til(
        start: str = "0001-01-01",
        end: str = "9999-12-31",
        cursor: int = 0,
        limit: int = 50,
    ):
        return til.listing(start, end, cursor, limit)

    @app.get("/api/til/{local_date}")
    def til_detail(local_date: str):
        return til.detail(local_date)

    @app.post("/api/til/{local_date}/prepare")
    def prepare_til(local_date: str, body: dict):
        return publish.automatic(til.prepare(local_date, body))

    @app.patch("/api/til/{local_date}")
    def edit_til(local_date: str, body: dict):
        return publish.automatic(til.prepare(local_date, body, True))

    @app.post("/api/til/{local_date}/revisions/{revision}/accept")
    def accept_til(local_date: str, revision: int):
        return publish.automatic(til.decide(local_date, revision, True))

    @app.post("/api/til/{local_date}/revisions/{revision}/reject")
    def reject_til(local_date: str, revision: int):
        return til.decide(local_date, revision, False)

    @app.get("/api/til/{local_date}/velog")
    def velog(local_date: str):
        return til.velog(local_date)

    @app.post("/api/day/close")
    def close_day(body: dict):
        return publish.automatic(til.close(body), close=True)

    @app.post("/api/settings/git/verify")
    def verify_git():
        return publish.verify()

    @app.post("/api/til/{local_date}/publish")
    def publish_til(local_date: str, body: dict):
        return publish.publish(local_date, body)

    @app.post("/api/til/{local_date}/reconcile")
    def reconcile_til(local_date: str, body: dict):
        return publish.run(local_date, body.get("revision"), "git", reconcile=True)
