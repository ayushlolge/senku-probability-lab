from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from lesson import Problem
from storage import LessonStore
from test_lesson import request


class SavedProgress(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory()))/"progress.sqlite3"
        self.db = LessonStore(self.path)
        self.view, self.token = self.db.open()

    def move(self, kind, **args):
        body = request(self.view, dict(type=kind, **args))
        self.view = self.db.submit(self.token, body)
        return self.view

    def row(self, skill):
        return next(item for item in self.view["progress"]["rows"] if item["skill"]==skill)

    def test_restart_mid_check_and_retry(self):
        body = request(self.view,dict(type="select",value=["26"]))
        first = self.db.submit(self.token, body)
        self.db = LessonStore(self.path)
        self.view, _ = self.db.open(self.token)
        self.assertEqual(json.dumps(first,sort_keys=True),json.dumps(self.view,sort_keys=True))
        self.assertEqual(self.row("pool")["status"],"retry")
        self.move("check",value=["26","62"])
        self.assertEqual(self.row("pool")["rounds"],1)
        self.assertEqual(self.db.submit(self.token,body)["revision"],1)
        self.assertEqual(self.db.open(self.token)[0]["revision"],2)
        with self.assertRaises(Problem):
            self.db.submit(self.token,dict(body,event=dict(type="show")))
        self.move("select",value=["26","35","44","53","62"])
        self.assertEqual(self.row("pool")["status"],"corrected")
        self.move("select",value=["26","44","62"])
        self.assertEqual(self.row("part")["status"],"first")
        self.move("fraction",value="3/5")
        self.assertEqual(self.row("number")["status"],"first")
        self.assertEqual(self.view["progress"]["next"]["skill"],"pool")
        self.move("target_practice")
        self.assertEqual((self.view["topic"],self.view["phase"]),("cards","pool"))

    def test_calculation_recovery_launches_prefilled_practice(self):
        self.move("select",value=["26","35","44","53","62"])
        self.move("select",value=["26","44","62"])
        self.move("fraction",value="3/36")
        self.move("check",value="5")
        self.move("fraction",value="3/5")
        self.assertEqual(self.row("number")["status"],"corrected")
        self.assertIn("turning the counts",self.view["progress"]["next"]["reason"])
        self.move("target_practice")
        self.assertEqual(self.view["phase"],"number")
        self.assertIn("Simplify only",self.view["turn"])
        self.assertEqual((len(self.view["pool"]),len(self.view["part"])),(12,3))
        self.assertEqual(self.row("pool")["rounds"],1)
        self.move("fraction",value="25%")
        self.assertEqual(self.row("number")["status"],"guided")
        self.assertEqual(self.row("number")["rounds"],2)

    def test_same_fraction_error_with_a_different_followup(self):
        self.move("select",value=["26","35","44","53","62"])
        self.move("select",value=["26","44","62"])
        self.move("fraction",value="3/36")
        self.move("check",value="36")
        self.move("fraction",value="3/5")
        self.assertIn("denominator",self.view["progress"]["next"]["reason"])
        self.move("target_practice")
        self.assertIn("unmarked ones",self.view["turn"])

    def test_prediction_is_separate_and_can_be_retried_in_new_mix(self):
        self.move("topic",value="bags")
        self.move("select",value=["ar","br"])
        self.move("select",value=["ar"])
        self.move("fraction",value="50%")
        self.assertTrue(self.view["progress"]["next"]["resume"])
        self.move("predict_mix",value="50%")
        self.assertEqual(self.row("number")["status"],"first")
        self.assertEqual(self.row("compare")["status"],"retry")
        self.move("target_practice")
        self.assertEqual((self.view["tickets"],self.view["phase"]),(3,"number"))
        self.move("fraction",value="27/34")
        self.assertEqual(self.row("compare")["status"],"first")
        self.assertEqual(self.row("compare")["rounds"],2)

    def test_question_scrubbing_and_resume_after_detector(self):
        text = "private unrecognised canary 8765432"
        self.move("ask",text=text,target=None)
        self.assertFalse(self.view["progress"]["next"])
        self.move("topic",value="cards")
        self.move("select",value=["HA"])
        self.move("topic",value="detector")
        self.move("run",value="")
        self.db = LessonStore(self.path)
        self.view,_ = self.db.open(self.token)
        self.assertEqual(self.view["phase"],"construct")
        self.move("topic",value="cards")
        self.assertEqual(self.view["pool"],["HA"])
        self.assertIn("HA",self.view["check"]["tiles"])
        for marker in (text,self.token):
            self.assertNotIn(marker.encode(),self.path.read_bytes())

    def test_reset_requires_owner_confirmation_and_current_revision(self):
        other, token = self.db.open()
        self.db.submit(token,request(other,dict(type="show")))
        self.move("select",value=["26"])
        args = dict(session_id=self.view["session_id"],revision=1,confirm="delete-progress")
        for candidate,data in [(token,args),(self.token,dict(args,revision=0)),
                               (self.token,dict(args,confirm="no"))]:
            with self.assertRaises(Problem):
                self.db.reset(candidate,data)
        self.db.reset(self.token,args)
        self.assertEqual(self.db.open(token)[0]["phase"],"done")
        with closing(sqlite3.connect(self.path)) as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM sessions").fetchone()[0],1)
            self.assertEqual(conn.execute("SELECT count(*) FROM attempts").fetchone()[0],0)
            self.assertEqual(conn.execute("SELECT count(*) FROM events").fetchone()[0],1)
            self.assertEqual(conn.execute("SELECT count(*) FROM evidence").fetchone()[0],1)
        new, newtoken = self.db.open(self.token)
        self.assertNotEqual(newtoken,self.token)
        self.assertIsNone(new["progress"]["next"])

    def test_two_writers_and_failed_commit(self):
        def submit(tile):
            try:
                return self.db.submit(self.token,request(self.view,dict(type="select",value=[tile])))["revision"]
            except Problem as exc:
                return exc.status
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(submit,["26","35"])),[1,409])
        self.view,_ = self.db.open(self.token)
        with closing(sqlite3.connect(self.path)) as conn:
            conn.execute("CREATE TRIGGER fail BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT,'test'); END;")
        with self.assertRaises(Problem) as exc:
            self.move("edit")
        self.assertEqual(exc.exception.status,503)
        self.assertEqual(self.db.open(self.token)[0],self.view)
