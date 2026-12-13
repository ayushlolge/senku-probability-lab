"""Start the lesson after checking that the selected local endpoint responds."""
from contextlib import contextmanager, ExitStack
import errno
import importlib.util
import sys
import threading
import webbrowser
from urllib.request import build_opener, ProxyHandler

from server import LocalServer
from storage import profile_path


def has_api():
    return all(importlib.util.find_spec(n) for n in ("fastapi", "uvicorn", "pydantic"))


@contextmanager
def offline(port, path=None):
    with LocalServer(port,path=path) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield "http://"+server.host
        finally:
            server.shutdown()


def main():
    if has_api() and "--offline" not in sys.argv:
        from api import running_api as start
        name = "FastAPI"
    else:
        name, start = "Standard library", offline
        print("Offline mode. Run Install_Senku.cmd for FastAPI and browser tests.")
    with ExitStack() as stack:
        try:
            url=stack.enter_context(start(8765,path=profile_path()))
        except OSError as exc:
            if exc.errno != errno.EADDRINUSE and getattr(exc,"winerror",None) != 10048:
                raise
            url=stack.enter_context(start(0,path=profile_path()))
        lesson = url + "/lesson"
        with build_opener(ProxyHandler({})).open(lesson, timeout=5) as response:
            if response.status != 200 or b"/app.js" not in response.read():
                raise RuntimeError("Lesson readiness check failed.")
        print(f"Senku ({name}) ready at {lesson}\nKeep this window open. Ctrl+C stops the lesson.", flush=True)
        if "--open" in sys.argv:
            webbrowser.open(lesson)
        try:
            while True:
                threading.Event().wait(1)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
