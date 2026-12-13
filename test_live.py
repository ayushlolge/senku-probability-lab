"""Integration tests using a real loopback socket, private ephemeral server and cookie jar."""
from http.cookiejar import CookieJar
from threading import Thread
from urllib.request import build_opener, HTTPCookieProcessor, ProxyHandler, Request
from urllib.error import HTTPError
import unittest
import json

from server import LocalServer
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
        for move in [dict(type="run", value="50%"), rule("fp"),
                     dict(type="confirm"), dict(type="change", value="")]:
            payload = request(view, move)
            view = self.post(payload)
            self.assertEqual(self.post(payload), view)
            self.assertEqual(json.loads(self.get("/api/session")), view)
        self.assertEqual(view["revision"], 4)
        self.assertEqual(view["counts"]["fp"], 198)
        self.assertIn("1/3", view["result"])

    def test_two_browsers_cannot_cross_sessions(self):
        view = json.loads(self.get("/api/session"))
        self.browser = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
        other = json.loads(self.get("/api/session"))
        self.assertNotEqual(view["session_id"], other["session_id"])
        with self.assertRaises(HTTPError) as failure:
            self.post(request(view, dict(type="run", value="")))
        self.assertEqual(failure.exception.code, 409)
        self.assertEqual(json.loads(self.get("/api/session")), other)
