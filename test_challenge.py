import unittest
from fractions import Fraction
from lesson import Lesson, Problem
from test_lesson import request


class Mission(unittest.TestCase):
    def start(self):
        self.s = Lesson()
        self.go("help")
        return self.go("mission")

    def go(self, kind, **fields):
        return self.s.apply(request(self.s.public(),dict(type=kind,**fields)))

    def test_boundary_and_full_dial(self):
        for k in range(101):
            with self.subTest(k=k):
                self.start()
                view = self.go("submit_limit",value=k)
                score = self.s.attempts[-1]["criteria"]
                self.assertEqual(score["meets"], k <= 11)
                self.assertEqual(view["phase"] == "justify", k == 11)
                self.assertFalse(view["result"])

    def test_bad_input_and_retries(self):
        start = self.start()
        for x in [False,"11",11.0,-1,101]:
            with self.assertRaises(Problem):
                self.go("submit_limit", value=x)
        self.assertEqual(self.s.public(),start)
        self.assertFalse(self.s.attempts)
        move = request(start, dict(type="submit_limit",value=11))
        self.assertEqual(self.s.apply(move),self.s.apply(move))
        self.assertEqual(len(self.s.attempts),1)
        self.assertIn("entire",self.go("submit_total",value="33")["turn"])
        done = self.go("submit_total",value="132")
        self.assertTrue(done["solved"] and done["assisted"])
        self.assertEqual(self.s.attempts[0]["help_before"],0)

    def test_cue_budget_and_help(self):
        self.start()
        for k in [12,13,14]:
            view = self.go("submit_limit",value=k)
        self.assertEqual(view["phase"],"boundary")
        self.assertFalse(view["solved"])
        self.assertTrue(view["assisted"])
        self.assertFalse(self.go("practice")["assisted"])
        self.assertFalse(self.go("show_step")["solved"])

    def test_new_context(self):
        self.start()
        cases=set()
        for i in range(4):
            view=self.go("practice")
            self.assertFalse(view["result"])
            self.assertNotIn("counts",view)
            c=view["case"]
            self.assertNotEqual(c["caught"],c["false"])
            cases.add(tuple(c.values()))
            total=c["caught"]+c["false"]
            reply=self.go("solve_case",part=str(c["caught"]),pool=str(total))
            self.assertTrue(reply["solved"])
            self.assertFalse(reply["assisted"])
            self.assertTrue(reply["result"].endswith(str(Fraction(c["caught"],total))))
        self.assertEqual(len(cases),4)
        self.assertNotIn("case",self.go("new"))

    def test_wrong_numerator_and_wrong_pool(self):
        self.start()
        self.go("practice")
        for part,pool in [("16","40"),("24","30")]:
            self.go("solve_case",part=part,pool=pool)
        a,b=self.s.attempts[-2:]
        self.assertEqual(a["criteria"],dict(pool=True,overlap=False))
        self.assertEqual(b["criteria"],dict(pool=False,overlap=True))
        self.assertEqual(b["help_before"],2)
