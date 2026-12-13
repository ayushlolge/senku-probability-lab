"""FastAPI transport for the existing lesson protocol, run through launch.py."""
import asyncio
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
from storage import LessonStore
from server import FILES, ROOT


class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    session_id: str = Field(max_length=128)
    task_id: str = Field(max_length=128)
    event_id: str = Field(max_length=64)
    snapshot_id: str = Field(max_length=128)
    revision: int = Field(ge=0)
    event: dict


def create_app(host: str, store):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    cookie = store.cookie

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
        return {"status":"ok", "transport":"fastapi", "storage":"sqlite"}

    @app.get("/api/session")
    async def session(request: Request):
        token = request.cookies.get(cookie)
        try:
            view, token = await asyncio.to_thread(store.open, token)
        except Problem as exc:
            return JSONResponse({"error":str(exc)},exc.status)
        response = JSONResponse(view)
        response.set_cookie(cookie, token, max_age=31536000, path="/api", httponly=True, samesite="strict")
        return response

    @app.post("/api/turns")
    @app.post("/api/reset")
    async def turns(request: Request):
        token = request.cookies.get(cookie)
        if request.headers.get("content-type","").split(";")[0].strip().lower() != "application/json":
            return JSONResponse({"error":"JSON required."},415)
        raw = bytearray()
        async for chunk in request.stream():
            if len(raw)+len(chunk) > 16384:
                return JSONResponse({"error":"Submission too large."},413)
            raw.extend(chunk)
        try:
            data = json.loads(raw.decode("utf-8"))
            if request.url.path == "/api/reset":
                return await asyncio.to_thread(store.reset, token, data)
            return await asyncio.to_thread(store.submit, token, Turn.model_validate(data).model_dump())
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
def running_api(port=0, path=None):
    """Reserve the actual port before binding cookies, origin checks and test URLs."""
    from contextlib import closing
    with socket.socket() as sock, closing(LessonStore(path)) as store:
        sock.bind(("127.0.0.1", port))
        host = f"127.0.0.1:{sock.getsockname()[1]}"
        config = uvicorn.Config(create_app(host, store), host="127.0.0.1",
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
