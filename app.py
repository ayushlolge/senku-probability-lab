"""Public guided demo. Rebuild from a bounded log of validated actions, never a client snapshot."""
import json
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from starlette.concurrency import run_in_threadpool

from examples import Studio
from lesson import Problem, groups, require
from server import FILES, ROOT

app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
LIMIT = 500


def advance(studio, event, replay=False):
    if type(event) is not dict or type(event.get("type")) is not str:
        raise Problem("Invalid action.")
    kind = event["type"]
    if replay and kind == "cue":
        require(event, "type", "level", "skill")
        level, skill = event["level"], event["skill"]
        if (not studio.example or type(level) is not int or level not in range(5)
                or skill not in ("pool", "part", "number", "compare", "done")):
            raise Problem("Invalid help record.")
        if level:
            studio.example.assist(level, skill)
        studio.revision += 1
        return None, event
    if kind not in studio.legal() or (replay and kind=="ask"):
        raise Problem("This action is unavailable here.")
    if kind == "commit":
        require(event,"type","pool","part")
        event = dict(type=kind,pool=groups(event["pool"]),part=groups(event["part"]))
    if kind == "ask":
        before = studio.example.skill_help.copy()
    reply = studio.step(event)
    if kind == "ask":
        # Only an assistance change belongs in browser storage. Drop all free text.
        event = dict(type="cue", level=0, skill="done")
        for skill, level in studio.example.skill_help.items():
            if before.get(skill,0) < level:
                event = dict(type="cue", level=level, skill=skill)
                break
    studio.revision += 1
    return reply, event


def play(data):
    require(data, "history", "event")
    history, event = data["history"], data["event"]
    if type(history) is not list or len(history)>LIMIT:
        raise Problem("Invalid practice history.")
    studio = Studio()
    for past in history:
        advance(studio, past, replay=True)
    reply = saved = None
    if event is not None:
        if len(history)==LIMIT:
            raise Problem("This preview reached 500 moves. Reset progress to start a new round.")
        reply, saved = advance(studio, event)
    view = studio.public()
    if reply is not None:
        view["reply"] = reply
    return dict(view=view, saved=saved)


@app.middleware("http")
async def headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'"
    )
    return response


@app.get("/api/v1/health")
def health():
    return {"status":"ok","transport":"fastapi","storage":"browser"}


@app.post("/api/play")
async def submit(request: Request):
    if request.headers.get("content-type","").split(";")[0].strip().lower() != "application/json":
        return JSONResponse({"error":"JSON required."},415)
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw)+len(chunk)>262144:
            return JSONResponse({"error":"Practice history is too large."},413)
        raw.extend(chunk)
    try:
        return await run_in_threadpool(play, json.loads(raw.decode("utf-8")))
    except Problem as exc:
        return JSONResponse({"error":str(exc)},exc.status)
    except (ValueError, RecursionError, UnicodeError):
        return JSONResponse({"error":"Invalid lesson input."},400)


def asset(name, mime):
    content = (ROOT/name).read_bytes()
    if name=="index.html":
        content = content.replace(b'<script defer src="/app.js">',b'<script defer src="/hosted.js"></script><script defer src="/app.js">')
        content = content.replace(b'Local session', b'Online demo').replace(b'Saved on this device', b'Saved in this browser')
        content = content.replace(b'Submitted work and hints stay on this device.',
            b'Your browser stores your moves and sends them to Senku for each turn. Questions are processed without saving their text.')
    async def serve():
        return Response(content,media_type=mime)
    return serve


for path, (name,mime) in {**FILES, "/hosted.js":("hosted.js","text/javascript")}.items():
    app.add_api_route(path,asset(name,mime),methods=["GET"])
