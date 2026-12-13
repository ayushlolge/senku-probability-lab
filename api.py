"""FastAPI transport for the existing lesson protocol, run through launch.py."""
import secrets
from contextlib import contextmanager
import json
import socket
import threading
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError
import uvicorn

from lesson import Problem
from examples import Studio
from server import FILES, ROOT


class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    session_id: str = Field(max_length=128)
    task_id: str = Field(max_length=128)
    event_id: str = Field(max_length=64)
    snapshot_id: str = Field(max_length=128)
    revision: int = Field(ge=0)
    event: dict


def create_app(host: str):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    sessions = {}
    cookie = "senku_" + host.rsplit(":", 1)[1]

    @app.middleware("http")
    async def boundaries(request: Request, call_next):
        if request.headers.get("host") != host or (
            request.method == "POST" and request.headers.get("origin") != "http://" + host
        ):
            return JSONResponse({"error":"Use the local lesson address."}, 403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"
        )
        return response

    @app.get("/api/v1/health")
    async def health():
        return {"status":"ok", "transport":"fastapi", "storage":"memory"}

    @app.get("/api/session")
    async def session(request: Request):
        token = request.cookies.get(cookie)
        if token in sessions:
            return sessions[token].public()
        token = secrets.token_urlsafe(32)
        sessions[token] = lesson = Studio()
        response = JSONResponse(lesson.public())
        response.set_cookie(cookie, token, httponly=True, samesite="strict")
        return response

    @app.post("/api/turns")
    async def turns(request: Request):
        lesson = sessions.get(request.cookies.get(cookie))
        if lesson is None:
            return JSONResponse({"error":"Session expired. Reload the lesson."},404)
        if request.headers.get("content-type","").split(";")[0].strip().lower() != "application/json":
            return JSONResponse({"error":"JSON required."},415)
        raw = bytearray()
        async for chunk in request.stream():
            if len(raw)+len(chunk) > 16384:
                return JSONResponse({"error":"Submission too large."},413)
            raw.extend(chunk)
        try:
            data = json.loads(raw.decode("utf-8"))
            # No await within this state transition. One event loop owns the sessions.
            return lesson.apply(Turn.model_validate(data).model_dump())
        except Problem as exc:
            return JSONResponse({"error":str(exc)},exc.status)
        except ValidationError:
            return JSONResponse({"error":"Check the lesson request fields."},422)
        except (ValueError, RecursionError):
            return JSONResponse({"error":"Invalid JSON."},400)

    def asset(name, mime):
        content = (ROOT/name).read_bytes()
        async def serve():
            return Response(content, media_type=mime)
        return serve

    for path,(name,mime) in FILES.items():
        app.add_api_route(path, asset(name,mime), methods=["GET"])
    return app


@contextmanager
def running_api(port=0):
    """Reserve the actual port before binding cookies, origin checks and test URLs."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", port))
        host = f"127.0.0.1:{sock.getsockname()[1]}"
        config = uvicorn.Config(create_app(host), host="127.0.0.1",
                                port=sock.getsockname()[1], log_level="warning",
                                proxy_headers=False, ws="none", lifespan="off")
        service = uvicorn.Server(config)
        worker = threading.Thread(target=service.run, kwargs={"sockets":[sock]}, daemon=True)
        worker.start()
        try:
            deadline = time.monotonic()+8
            while not service.started:
                if not worker.is_alive() or time.monotonic() > deadline:
                    raise RuntimeError("FastAPI did not start. Check the Uvicorn error above.")
                time.sleep(.02)
            yield "http://" + host
        finally:
            service.should_exit = True
            worker.join(timeout=5)
