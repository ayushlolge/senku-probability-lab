import unittest

from examples import Studio
from lesson import Problem
from test_lesson import request


class FamiliarExamples(unittest.TestCase):
    def setUp(self):
        self.s = Studio()

    def move(self, action, value=None):
        data = {"type": action}
        if value is not None:
            data["value"] = value
        return self.s.apply(request(self.s.public(), data))

    def test_dice_and_reverse(self):
        start = self.s.public()
        self.assertEqual(start["topic"], "dice")
        self.assertEqual(len(start["ids"]), 36)
        self.assertEqual(start["pool"], [])
        self.assertFalse(start["result"])
        self.assertIn("swapping", self.move("select", ["26", "35", "44"])["turn"])
        self.move("select", ["26", "35", "44", "53", "62"])
        self.move("select", ["26", "44", "62"])
        self.assertEqual(self.move("fraction", "60%")["result"], "3 / 5")
        self.move("reverse")
        v = self.move("show")
        self.assertEqual(v["result"], "3 / 9 = 1/3")
        self.assertTrue(v["assisted"])

    def test_cards_and_invalid_selections(self):
        view = self.move("topic", "cards")
        self.assertEqual(len(set(view["ids"])), 52)
        for choice in ([], ["26"], ["HJ", "HJ"]):
            with self.assertRaises(Problem):
                self.move("select", choice)
        self.assertFalse(self.s.attempts)
        self.assertIn("ace", self.move("select", ["HA"])["turn"])
        self.assertEqual(self.move("show")["result"], "3 / 12 = 1/4")
        self.move("reverse")
        self.assertEqual(self.move("show")["result"], "3 / 13")

    def test_bag_weights(self):
        self.move("topic", "bags")
        with self.assertRaises(Problem):
            self.move("tickets", 5)
        self.move("show")
        for a in [1, 3, 5, 9]:
            view = self.move("tickets", a)
            self.assertEqual(sum(view["weights"].values()), 100)
            self.assertEqual(view["weights"]["ar"], 9*a)
            self.assertEqual(view["weights"]["br"], 10-a)
            self.assertTrue(view["result"].startswith(f"{9*a} / {8*a+10}"))
        self.move("reverse")
        self.assertTrue(self.move("show")["result"].endswith("9/10"))

    def test_resume_and_stale_submission(self):
        old = self.move("select", ["26", "35", "44", "53", "62"])
        self.move("topic", "detector")
        self.move("run", "")
        v = self.move("topic", "dice")
        self.assertEqual(v["phase"], "part")
        self.assertEqual(v["pool"], old["pool"])
        with self.assertRaises(Problem):
            self.s.apply(request(old, {"type": "show"}))
        self.assertEqual(self.move("topic", "detector")["phase"], "construct")
