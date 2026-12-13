"""Integration tests using a real loopback socket, private ephemeral server and cookie jar."""
from http.cookiejar import CookieJar
from threading import Thread
from urllib.request import build_opener, HTTPCookieProcessor, ProxyHandler, Request
from urllib.error import HTTPError
import unittest
import json

from server import LocalServer
from launch import has_api
from test_lesson import request, rule


class LiveLesson(unittest.TestCase):
    def setUp(self):
        app = LocalServer()
        self.addCleanup(app.server_close)
        Thread(target=app.serve_forever, args=(0.05,), daemon=True).start()
        self.addCleanup(app.shutdown)
        self.url = "http://" + app.host
        self.browser = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))

    def get(self, path):
        with self.browser.open(self.url + path, timeout=4) as resp:
            return resp.read()

    def post(self, body):
        req = Request(self.url + "/api/turns", json.dumps(body).encode(),
                      {"Content-Type":"application/json", "Origin":self.url})
        with self.browser.open(req, timeout=4) as resp:
            return json.load(resp)

    def test_session_retry_and_complete_contrast(self):
        self.assertIn(b"/app.js", self.get("/lesson"))
        for path in ("/app.js", "/style.css"):
            self.assertTrue(self.get(path))
        view = json.loads(self.get("/api/session"))
        self.assertNotIn("counts", view)
        for move in [dict(type="topic",value="detector"),dict(type="run", value="50%"), rule("fp"),
                     dict(type="confirm"), dict(type="change", value=""),
                     dict(type="start_prior"), dict(type="predict_prior",value="50%"),
                     dict(type="set_prior",value=5)]:
            payload = request(view, move)
            view = self.post(payload)
            self.assertEqual(self.post(payload), view)
            self.assertEqual(json.loads(self.get("/api/session")), view)
        self.assertEqual(view["revision"], 8)
        self.assertEqual(view["counts"]["fp"], 95)
        self.assertIn("99/118", view["result"])

    def test_two_browsers_cannot_cross_sessions(self):
        view = json.loads(self.get("/api/session"))
        self.browser = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
        other = json.loads(self.get("/api/session"))
        self.assertNotEqual(view["session_id"], other["session_id"])
        with self.assertRaises(HTTPError) as failure:
            self.post(request(view, dict(type="run", value="")))
        self.assertEqual(failure.exception.code, 409)
        self.assertEqual(json.loads(self.get("/api/session")), other)


@unittest.skipUnless(has_api(), "Run Install_Senku.cmd for FastAPI integration tests")
class FastAPILesson(LiveLesson):
    def setUp(self):
        from api import running_api
        self.url = self.enterContext(running_api())
        self.browser = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))

    def test_transport_validation(self):
        self.assertEqual(json.loads(self.get("/api/v1/health"))["transport"], "fastapi")
        view = json.loads(self.get("/api/session"))
        move = request(view, dict(type="run", value=""))
        for raw, origin, mime, status in [
            (b"{}", "https://example.org", "application/json", 403),
            (b"{}", self.url, "text/plain", 415),
            (b"x"*16385, self.url, "application/json", 413),
            (b"{", self.url, "application/json", 400),
            (json.dumps(dict(move, revision=False)).encode(), self.url, "application/json", 422),
            (json.dumps(dict(move, grade=1)).encode(), self.url, "application/json", 422),
        ]:
            req = Request(self.url+"/api/turns", raw, {"Origin":origin, "Content-Type":mime})
            with self.assertRaises(HTTPError) as failed:
                self.browser.open(req, timeout=4)
            self.assertEqual(failed.exception.code, status)
        self.assertEqual(json.loads(self.get("/api/session")), view)
