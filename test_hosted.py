import json
import unittest

from launch import has_api
from lesson import Problem


@unittest.skipUnless(has_api(), "Install FastAPI to verify the public preview")
class HostedDemo(unittest.TestCase):
    def setUp(self):
        from app import play
        self.play = play
        self.history = []

    def turn(self, kind, **values):
        result = self.play(dict(history=self.history,event=dict(type=kind,**values)))
        self.history.append(result["saved"])
        return result["view"]

    def test_replay_filtered_questions(self):
        question="Why does order matter? Private canary"
        self.turn("ask",text=question,target="26")
        self.assertNotIn(question,json.dumps(self.history))
        self.turn("select",value=["26","35","44","53","62"])
        resumed=self.play(dict(history=self.history,event=None))["view"]
        self.assertEqual(resumed["phase"],"part")
        self.assertEqual(resumed["progress"]["rows"][0]["status"],"guided")
        self.assertNotIn("reply",resumed)
        self.assertEqual(self.play(dict(history=[],event=None))["view"]["pool"],[])

    def test_invalid_history(self):
        for log in [[dict(type="ask",target=None,text="why")],[dict(type="commit")],
                    [dict(type="cue",level=99,skill="part")],[dict(type="show")]*501]:
            with self.assertRaises(Problem):
                self.play(dict(history=log,event=None))

    def test_replayed_detector(self):
        self.turn("topic",value="detector")
        self.turn("run",value="")
        self.turn("commit",pool=["fp","tp"],part=["tp"])
        self.assertEqual(self.turn("answer",value="1/2")["phase"],"review")
