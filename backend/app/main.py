import os
import secrets
from pathlib import Path
from uuid import UUID

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from backend.app.api.routes import install
from backend.app.services.sessions import startup

TOKEN = secrets.token_urlsafe(32)
PORT = int(os.getenv("ASL_PORT", "8877"))
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def local_only(request, call_next):
    host = request.headers.get("host")
    if host not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}") or (
        request.method not in ("GET", "HEAD")
        and (
            request.headers.get("origin") != f"http://{host}"
            or not secrets.compare_digest(
                request.headers.get("x-asl-token", "").encode(), TOKEN.encode()
            )
        )
    ):
        return JSONResponse(
            {
                "code": "forbidden",
                "message": "접근 거부",
                "retryable": False,
                "request_id": None,
            },
            403,
        )
    if request.method in ("POST", "PATCH") and request.url.path != "/api/artifacts":
        try:
            data = await request.json()
            if isinstance(data, dict) and "request_id" in data:
                request.state.rid = str(UUID(str(data["request_id"])))
        except ValueError, UnicodeDecodeError:
            pass
    if request.method == "GET" and request.url.path in ("/", "/index.html"):
        html = Path("frontend/dist/index.html").read_text(encoding="utf8")
        response = HTMLResponse(
            html.replace(
                "<title>", f'<meta name="asl-token" content="{TOKEN}"><title>'
            ),
            headers={"Cache-Control": "no-store"},
        )
    else:
        response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return JSONResponse(
        dict(
            code="not_found" if exc.status_code == 404 else "invalid_input",
            message="요청한 경로를 확인해 주세요.",
            retryable=False,
            request_id=getattr(request.state, "rid", None),
        ),
        exc.status_code,
    )


@app.get("/api/health")
def health():
    return {"schema": "B"}


install(app)
app.mount("/", StaticFiles(directory="frontend/dist", html=True, check_dir=False))
if __name__ == "__main__":
    startup()
    from backend.app.services import closing

    stop, worker = closing.start()
    try:
        uvicorn.run(app, host="127.0.0.1", port=PORT, access_log=False)
    finally:
        stop.set()
        worker.join(timeout=3)
