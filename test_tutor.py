import unittest

from examples import Studio
from lesson import Problem
from test_lesson import request


class TutorTests(unittest.TestCase):
    def setUp(self):
        self.s = Studio()

    def move(self, kind, **fields):
        return self.s.apply(request(self.s.public(), dict(type=kind, **fields)))

    def ask(self, text, target=None):
        return self.move("ask", text=text, target=target)["reply"]

    def test_point_preserves_mistake_and_help_history(self):
        before = self.move("select", value=["26"])
        answer = self.ask("Explain this outcome", "35")
        self.assertIn("Green 3 plus gold 5", answer["message"])
        self.assertEqual(self.ask("Why does order matter?", "35")["focus"], ["35", "53"])
        self.assertEqual(self.ask("Why count twice?", "44")["focus"], ["44"])
        self.ask("What does given mean?")
        self.assertEqual(self.s.example.probes, 1)
        self.assertEqual(len(self.s.attempts), 1)
        self.assertEqual(self.s.attempts[0]["help_before"], 0)
        for key in ("task_id", "snapshot_id", "turn", "phase", "pool", "part", "result"):
            self.assertEqual(self.s.public()[key], before[key])
        self.move("select", value=["26", "35", "44", "53", "62"])
        self.assertEqual(self.s.attempts[-1]["help_before"], 2)
        self.assertIn("5 surviving rolls", self.ask("Denominator?")["message"])

    def test_followups_refer_to_real_tiles_and_weights(self):
        pair = self.ask("Why count (3,5) and (5,3)?")
        self.assertEqual(pair["focus"], ["35", "53"])
        self.assertEqual(self.ask(pair["follow"])["focus"], ["44"])
        self.assertEqual(self.ask("Why (2,2)?")["focus"], ["22"])
        self.assertEqual(self.ask("Why not all 36?")["intent"], "pool")
        self.move("topic", value="cards")
        faces = self.ask("Is the ace of hearts a face card?")
        self.assertEqual(self.ask(faces["follow"])["focus"], ["HQ", "DQ"])
        self.move("topic", value="bags")
        paths = self.ask("How do paths work?")
        self.assertIn("are the same", self.ask(paths["follow"])["message"])
        self.move("show")
        self.move("tickets", value=5)
        self.assertIn("are different", self.ask(paths["follow"])["message"])

    def test_neutral_uncertainty_and_exact_replay(self):
        msg = "Tell me about Saturn"
        body = request(self.s.public(), dict(type="ask", text=msg, target=None))
        original = self.s.apply(body)
        self.assertEqual(original["reply"]["intent"], "clarify")
        self.assertEqual(self.ask("Why this one?")["intent"], "point")
        self.assertEqual(self.s.apply(body), original)
        self.assertNotIn(msg, repr(vars(self.s)))
        self.assertNotIn("reply", self.s.public())
        self.assertEqual(len(self.s.questions), 2)
        self.assertFalse(self.s.attempts)
        self.assertFalse(self.s.public()["assisted"])

    def test_cards_reverse_changes_clue(self):
        self.move("topic", value="cards")
        self.assertIn("outside", self.ask("Why this one?", "HA")["message"])
        self.assertEqual(self.ask("Is an ace a face card?", "SA")["focus"], ["SA", "SJ", "SQ", "SK"])
        self.move("show")
        self.move("reverse")
        self.assertIn("fits", self.ask("Explain this outcome", "HA")["message"])
        self.assertIn("heart", self.ask("What does given mean?")["message"])

    def test_paths_follow_current_weights(self):
        self.move("topic", value="bags")
        self.move("show")
        for n in [1,3,5,9]:
            view = self.move("tickets", value=n)
            for tile, weight in view["weights"].items():
                reply = self.ask("How many paths?", tile)
                self.assertIn(f"represents {weight} path", reply["message"])
                self.assertEqual(reply["focus"], [tile])

    def test_stale_or_invalid_asks_have_no_effect(self):
        old = request(self.s.public(), dict(type="ask", text="Why?", target="22"))
        self.move("topic", value="cards")
        with self.assertRaises(Problem):
            self.s.apply(old)
        for text, obj in [("",None), (None,None), ("x"*241,None), ("hi",[]), ("why","22")]:
            with self.assertRaises(Problem):
                self.ask(text, obj)
        with self.assertRaises(Problem):
            self.move("ask", text="why", target=None, extra=True)
        self.move("topic", value="detector")
        with self.assertRaises(Problem):
            self.ask("Why?")
        self.assertEqual(self.s.revision, 2)
        self.assertFalse(self.s.questions)
