import unittest

from examples import Studio, Example
from lesson import Problem
from test_lesson import request


class AdaptiveChecks(unittest.TestCase):
    def setUp(self):
        self.s = Studio()

    def move(self, kind, value=None):
        event = dict(type=kind)
        if value is not None:
            event["value"] = value
        return self.s.apply(request(self.s.public(), event))

    def test_same_error_different_feedback(self):
        initial = ["26","35","44"]
        view = self.move("select", initial)
        self.assertEqual(set(view["check"]), {"mode","tiles"})
        self.assertEqual(view["check"]["tiles"], ("11","26","62"))
        self.assertIsNone(view["guide"])
        success = self.move("check", ["62","26"])
        self.assertEqual(success["guide"]["tiles"], ["62"])
        self.assertEqual(success["phase"], "pool")
        self.assertEqual(success["pool"], initial)
        self.assertEqual(len(self.s.attempts), 1)
        self.assertEqual(self.s.attempts[0]["help_before"], 0)
        self.assertTrue(self.s.checks[0]["correct"])
        other = Studio()
        other.apply(request(other.public(), dict(type="select",value=initial)))
        teach = other.apply(request(other.public(), dict(type="check",value=["26"])))
        self.assertEqual(teach["guide"]["tiles"], ["11","26","62"])
        self.assertIn("separately", teach["turn"])
        self.assertFalse(other.checks[0]["correct"])
        other.apply(request(other.public(),dict(type="select",value=["26","35","44","53","62"])))
        self.assertEqual([a["help_before"] for a in other.attempts], [0,3])
        self.assertEqual(other.attempts[0]["value"], initial)

    def test_second_prompt_is_different_and_bounded(self):
        self.move("select",["26"])
        self.move("check",["26"])
        v = self.move("select",["26"])
        self.assertIn("leave out", v["turn"])
        self.move("topic","cards")
        view = self.move("topic","dice")
        self.assertEqual(view["check"],v["check"])
        self.move("check",["11"])
        self.assertTrue(self.s.checks[-1]["correct"])
        done = self.move("select",["26"])
        self.assertIsNone(done["check"])
        self.assertIsNone(done["guide"])
        self.assertEqual(done["phase"],"done")
        self.assertEqual(len(self.s.checks),2)

    def test_reversal_and_overlap_get_a_discriminating_sample(self):
        for name in ("dice","cards","bags"):
            for reverse in (True,False):
                for pattern in ("other","hit"):
                    self.s = Studio()
                    self.s.example = Example(name, reverse)
                    ids,_,_,pool,other,hit = self.s.example.sets()
                    v = self.move("select",sorted(other if pattern=="other" else hit))
                    tiles = set(v["check"]["tiles"])
                    self.assertTrue(tiles & (pool-other))
                    self.assertTrue(tiles & (other-pool))
                    self.assertTrue(tiles & hit)
                    self.move("check",sorted(tiles & pool))
                    self.assertTrue(self.s.checks[-1]["correct"])
                    self.move("select",sorted(pool))
                    self.assertEqual(self.s.example.probes,0)
                    v = self.move("select",sorted(pool-hit))
                    self.assertLessEqual(set(v["check"]["tiles"]),pool)
                    self.assertEqual(self.s.example.probes,1)

    def test_edit_help_stale_and_replay(self):
        self.move("topic","cards")
        v = self.move("select",["SA"])
        self.assertEqual(set(v["check"]["tiles"]),{"SA","SJ","S10"})
        for bad in (["HA"],["SJ","SJ"],"SJ",[[1]]):
            with self.assertRaises(Problem):
                self.move("check",bad)
        self.assertEqual(v,self.s.public())
        self.assertFalse(self.s.checks)
        stale=request(v,dict(type="check",value=["SJ"]))
        self.move("edit")
        with self.assertRaises(Problem):
            self.s.apply(stale)
        self.assertEqual(self.s.public()["pool"],["SA"])
        self.assertNotIn("check",self.s.legal())
        view = self.move("select",["SA"])
        req = request(view, dict(type="check",value=["SA","S10"]))
        answered = self.s.apply(req)
        self.assertEqual(answered,self.s.apply(req))
        self.assertEqual(len(self.s.checks),1)
        self.assertIsNone(self.move("show")["guide"])

    def test_arithmetic_check_and_original_input(self):
        self.move("select",["26","35","44","53","62"])
        self.move("select",["26","44","62"])
        v = self.move("fraction","3/36")
        self.assertEqual(v["previous_number"],"3/36")
        for value in ["-1","1/2",4,"",False]:
            with self.assertRaises(Problem):
                self.move("check",value)
        guided = self.move("check","5")
        self.assertTrue(guided["guide"]["show_part"])
        self.assertEqual(guided["previous_number"],"3/36")
        self.assertEqual(len(self.s.attempts),3)
        self.assertIn("top",self.move("fraction","2/5")["turn"])
        self.assertIn("marked count is 3",self.move("check","2")["turn"])
        done = self.move("fraction","60%")
        self.assertEqual(done["result"],"3 / 5")
        self.assertFalse(done["previous_number"])

    def test_bag_prediction_keeps_original_success(self):
        for prediction,correct in (("1/2",False),("90%",True),("1/5",False)):
            self.s = Studio()
            self.move("topic","bags")
            self.move("select",["ar","br"])
            self.move("select",["ar"])
            first = self.move("fraction","50%")
            self.assertIn("predict_mix",first["allowed"])
            with self.assertRaises(Problem):
                self.move("predict_mix","1/0")
            self.assertEqual(self.s.public(),first)
            v = self.move("predict_mix",prediction)
            self.assertEqual(v["result"],"45 / 50 = 9/10")
            self.assertNotEqual(first["snapshot_id"],v["snapshot_id"])
            self.assertEqual(self.s.checks[-1]["correct"],correct)
            self.assertTrue(self.s.attempts[-1]["criteria"]["number"])
            self.assertEqual(self.s.attempts[-1]["tickets"],1)
            self.assertEqual(len(self.s.attempts),3)
            self.assertNotIn("predict_mix",v["allowed"])
            self.assertIsNone(self.move("tickets",3)["guide"])
