"""Exercise the real local application with a disposable Chrome or Edge profile."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from importlib.util import find_spec
from server import LocalServer, Handler, ROOT


class CheckHandler(Handler):
    def do_GET(self):
        if self.authorized() and self.path == "/check":
            self.server.done.clear()
            html = (ROOT/"index.html").read_bytes()
            html = html.replace(b"</body>", b'<img hidden alt="" src="/hold"></body>')
            self.send(html.replace(b"</head>", b'<script defer src="/check.js"></script></head>'),
                      mime="text/html")
        elif self.authorized() and self.path == "/hold":
            self.server.done.wait(14)
            self.send(b'<svg xmlns="http://www.w3.org/2000/svg"/>', mime="image/svg+xml")
        elif self.authorized() and self.path == "/complete":
            self.server.done.set()
            self.send({})
        elif self.authorized() and self.path == "/check.js":
            self.send(Path(__file__).with_name("check.js").read_bytes(), mime="text/javascript")
        else:
            super().do_GET()


def browsers():
    if len(sys.argv)>1:
        yield Path(sys.argv[1])
        return
    for base in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if base in os.environ:
            for suffix in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                yield Path(os.environ[base])/suffix
    for name in ["chromium","google-chrome","microsoft-edge"]:
        if shutil.which(name):
            yield Path(shutil.which(name))


def run(exe, url):
    for size in ("1280,900", "360,820"):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            result = subprocess.run([str(exe),"--headless","--disable-gpu","--no-first-run",
                "--no-default-browser-check","--user-data-dir="+temp,"--window-size="+size,
                "--dump-dom",url],capture_output=True,timeout=25)
            if b'data-check="passed"' not in result.stdout:
                print(exe.name, size, "exit", result.returncode, result.stderr[-400:],
                      result.stdout.partition(b"<body")[2][:200])
                return False
            print(exe.name, size, "passed")
    return True


if __name__ == "__main__":
    if find_spec("playwright"):
        from browser_live import main
        main()
        sys.exit(0)
    print("Playwright missing. Running the legacy standard-library browser check.")
    with LocalServer(handler=CheckHandler) as app:
        app.done = threading.Event()
        threading.Thread(target=app.serve_forever, daemon=True).start()
        try:
            for candidate in browsers():
                if not candidate.is_file():
                    continue
                try:
                    if run(candidate, "http://"+app.host+"/check"):
                        break
                except (OSError, subprocess.TimeoutExpired) as exc:
                    print(exc)
            else:
                sys.exit("Browser check incomplete. Run python browser_check.py with a Chrome or Edge executable path.")
        finally:
            app.shutdown()
