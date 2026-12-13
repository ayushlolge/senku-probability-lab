"""Run the public entrypoint on loopback and exercise the same lesson flows."""
import socket
import threading
import time

from playwright.sync_api import sync_playwright, expect
import uvicorn

from app import app
from browser_live import exercise


def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        url = "http://127.0.0.1:"+str(sock.getsockname()[1])
        engine = uvicorn.Server(uvicorn.Config(app,log_level="warning",ws="none"))
        worker = threading.Thread(target=engine.run,kwargs={"sockets":[sock]},daemon=True)
        worker.start()
        try:
            deadline = time.monotonic()+8
            while not engine.started:
                if time.monotonic()>deadline:
                    raise RuntimeError("Demo startup failed")
                time.sleep(.05)
            with sync_playwright() as p:
                browser=p.chromium.launch(channel="chrome",headless=True)
                for size in [(1280,900),(360,820)]:
                    exercise(browser,url,*size)
                page=browser.new_page()
                page.goto(url)
                page.locator("#out-26").click()
                page.locator(".go").click()
                expect(page.locator("#check-26")).to_be_visible()
                page.reload()
                expect(page.locator("#check-26")).to_be_visible()
                page.locator("#progress summary").click()
                page.locator("#clearProfile").click()
                page.locator("#deleteProgress").click()
                expect(page.locator("#check-26")).to_have_count(0)
                page.reload()
                expect(page.locator("#out-26")).to_have_attribute("aria-pressed","false")
                print("PASS hosted persistence and reset")
                browser.close()
        finally:
            engine.should_exit=True
            worker.join(timeout=5)


if __name__=="__main__":
    main()
