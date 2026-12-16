import os

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.api.routes import install
from backend.app.services.sessions import startup

PORT = int(os.getenv("ASL_PORT", "8765"))
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def local_only(request, call_next):
    host = request.headers.get("host")
    if host not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}") or (
        request.method not in ("GET", "HEAD")
        and request.headers.get("origin") != f"http://{host}"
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
    return await call_next(request)


@app.get("/api/health")
def health():
    return {"schema": "A0"}


install(app)
app.mount("/", StaticFiles(directory="frontend/dist", html=True, check_dir=False))
if __name__ == "__main__":
    startup()
    uvicorn.run(app, host="127.0.0.1", port=PORT, access_log=False)
