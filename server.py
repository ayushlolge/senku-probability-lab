"""Offline development transport. Run python server.py from any directory."""
import json
import threading
import webbrowser
from pathlib import Path
from http.cookies import SimpleCookie
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from lesson import Problem
from storage import LessonStore, profile_path

ROOT = Path(__file__).parent / "web"
FILES = {"/": ("index.html","text/html"), "/lesson": ("index.html","text/html"),
         "/tutor.js": ("tutor.js","text/javascript"),
         "/examples.js": ("examples.js","text/javascript"), "/examples.css": ("examples.css","text/css"),
         "/style.css": ("style.css","text/css"), "/app.js": ("app.js","text/javascript")}


class LocalServer(ThreadingHTTPServer):
    def __init__(self, port=0, handler=None, path=None):
        super().__init__(("127.0.0.1",port), handler or Handler)
        self.store = LessonStore(path)
        self.host = f"127.0.0.1:{self.server_port}"

    def server_close(self):
        super().server_close()
        if hasattr(self, "store"):
            self.store.close()


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def send(self, data, code=200, mime="application/json", cookie=None):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime+"; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        if cookie:
            self.send_header("Set-Cookie", f"{self.server.store.cookie}={cookie}; Path=/api; Max-Age=31536000; HttpOnly; SameSite=Strict")
        self.end_headers()
        self.wfile.write(raw)

    def authorized(self):
        return self.headers.get("Host") == self.server.host

    def session(self):
        jar = SimpleCookie(self.headers.get("Cookie",""))
        key = self.server.store.cookie
        return jar[key].value if key in jar else None

    def do_GET(self):
        if not self.authorized():
            return self.send({},403)
        if self.path in FILES:
            file,mime=FILES[self.path]
            return self.send((ROOT/file).read_bytes(), mime=mime)
        if self.path == "/api/session":
            try:
                view, token = self.server.store.open(self.session())
                return self.send(view,cookie=token)
            except Problem as ex:
                return self.send({"error":str(ex)},ex.status)
        self.send({},404)

    def do_POST(self):
        if not self.authorized() or self.headers.get("Origin") != "http://"+self.server.host:
            return self.send({},403)
        session = self.session()
        if self.path not in ("/api/turns", "/api/reset") or not session:
            return self.send({"error":"Session expired. Reload to start again."},404)
        if self.headers.get_content_type() != "application/json":
            return self.send({},415)
        try:
            length = int(self.headers.get("Content-Length","-1"))
            if not 0 < length <= 16384:
                return self.send({},413)
            data = json.loads(self.rfile.read(length))
            store = self.server.store
            view = store.reset(session,data) if self.path=="/api/reset" else store.submit(session,data)
        except Problem as ex:
            return self.send({"error":str(ex)},ex.status)
        except (ValueError,RecursionError):
            return self.send({"error":"Invalid request."},400)
        self.send(view)


if __name__ == "__main__":
    import sys
    try:
        server = LocalServer(8765,path=profile_path())
    except OSError as exc:
        import errno
        if exc.errno != errno.EADDRINUSE:
            raise
        server = LocalServer(path=profile_path())
    with server as app:
        url = "http://"+app.host+"/lesson"
        print(f"Senku is running at {url}\nKeep this window open. Press Ctrl+C to stop.",flush=True)
        if "--open" in sys.argv:
            threading.Timer(.4, webbrowser.open, args=(url,)).start()
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
