"""Guided detector challenge and unscaffolded count practice."""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from uuid import uuid4
import re

ACTIONS = {
    "tune": ["submit_limit", "show_step", "practice", "new"],
    "justify": ["submit_total", "show_step", "practice", "new"],
    "boundary": ["practice", "mission", "new"],
    "practice": ["solve_case", "show_step", "new"],
    "reflection": ["practice", "mission", "new"],
}
# Real detections, missed animals, false alerts, uneventful frames.
CASES = ((24, 6, 16, 154), (18, 7, 22, 113), (15, 5, 25, 155), (42, 8, 14, 136))


class Problem(Exception):
    def __init__(self, message, status=422):
        self.status = status
        super().__init__(message)


def require(obj, *keys):
    if type(obj) is not dict or set(obj) != set(keys):
        raise Problem("Unexpected fields. Reload the current lesson.")


def count(text):
    if type(text) is not str or not re.fullmatch(r"[0-9]{1,6}", text.strip()):
        raise Problem("Enter a whole number of cases in each box.")
    return int(text)


@dataclass
class Challenge:
    position: int = 33
    case_index: int = -1
    solved: bool = False

    def public(self, lesson):
        case = lesson.phase in ("practice", "reflection")
        key = f"camera/{self.case_index}" if case else f"mission/{self.position}"
        view = dict(session_id=lesson.sid, revision=lesson.revision, task_id=lesson.task,
                    phase=lesson.phase, turn=lesson.turn, result=lesson.result,
                    snapshot_id="snap_"+sha256(key.encode()).hexdigest(),
                    assisted=bool(lesson.help_level), allowed=lesson.legal())
        if case:
            view["case"] = dict(zip(("caught","missed","false","quiet"), CASES[self.case_index]))
        else:
            view["position"] = self.position
        if lesson.phase in ("reflection","boundary"):
            view["solved"] = self.solved
        return view

    def step(self, lesson, e):
        kind = e["type"]
        if kind == "solve_case":
            require(e,"type","part","pool")
            part, pool = count(e["part"]), count(e["pool"])
            if pool == 0:
                raise Problem("The reference group must contain at least one frame.")
            caught, missed, false, quiet = CASES[self.case_index]
            correct = part == caught and pool == caught+false
            lesson.record("camera_counts", [part,pool],
                          {"overlap":part == caught, "pool":pool == caught+false})
            if correct:
                self.finish(lesson, True)
            elif pool == caught+missed:
                self.prompt(lesson, "You counted every animal frame. We already know the camera sent an alert. Which frames did it send?")
            elif pool != caught+false:
                self.prompt(lesson, "Start with the notification list. What two kinds of frames can appear in it?")
            else:
                self.prompt(lesson, "Keep your total. Among the alerts, which frames actually contain an animal?")
        elif kind == "submit_limit":
            require(e,"type","value")
            k = e["value"]
            if type(k) is not int or not 0 <= k <= 100:
                raise Problem("Use the slider to choose a setting.")
            self.position = k
            share = Fraction(99, 99+3*k)
            meets = share >= Fraction(3,4)
            largest = meets and Fraction(99,102+3*k) < Fraction(3,4)
            lesson.record("detector_setting", 3*k, {"meets":meets,"largest":largest})
            if largest:
                lesson.phase = "justify"
                lesson.probes = 0
                lesson.turn = ("You found the limit. Suppose 99 real alerts make up exactly three quarters "
                               "of all alerts. How many alerts are there altogether?")
            elif meets:
                self.prompt(lesson, "That works, but there’s room for more false alerts. Move right until one more step would take you below 75%.")
            else:
                self.prompt(lesson, "Too many false alerts dilute the 99 real ones. Move left until the real share reaches at least 75%.")
        elif kind == "submit_total":
            require(e,"type","value")
            n = count(e["value"])
            lesson.record("boundary_total", n, {"total":n == 132})
            if n == 132:
                self.finish(lesson, True)
            elif n == 33:
                self.prompt(lesson, "33 is the false group. What is the size of the entire alert pool?")
            else:
                self.prompt(lesson, "Three equal parts contain 99 alerts. Find one part, then count all four parts.")
        else:
            require(e, "type")
            if kind == "show_step":
                return self.finish(lesson, False)
            lesson.task = uuid4().hex
            lesson.help_level = lesson.probes = 0
            lesson.result = ""
            self.solved = False
            if kind == "mission":
                self.position = 33
                lesson.phase = "tune"
                lesson.turn = ("Back at 1% fraud, the detector catches 99 frauds. Keep at least 75% of alerts real. "
                               "What’s the largest number of false alerts you can allow?")
            elif kind == "practice":
                self.case_index = (self.case_index+1) % len(CASES)
                lesson.phase = "practice"
                lesson.turn = ("A ranger opens one alert at random. What fraction of alerts show an animal? "
                               "Use the original frame counts, without simplifying.")

    def prompt(self, lesson, text):
        if lesson.probes >= 2:
            return self.finish(lesson, False)
        lesson.probes += 1
        lesson.help_level = 2
        lesson.turn = text

    def finish(self, lesson, solved):
        self.solved = solved
        if not solved:
            lesson.help_level = 4
        if lesson.phase == "practice":
            caught, _, false, _ = CASES[self.case_index]
            total = caught + false
            lesson.phase = "reflection"
            lesson.result = f"{caught} / {total} = {Fraction(caught,total)}"
            lesson.turn = (f"The camera sent {caught} animal alerts and {false} empty alerts. "
                           "Frames without an alert never enter the ranger’s list.")
        else:
            self.position = 11
            lesson.phase = "boundary"
            lesson.result = "99 / 132 = 75%"
            lesson.turn = ("Each quarter holds 33 alerts. Three quarters are genuine, leaving one quarter for false alerts. "
                           "Even one extra false alert would make the share 99 out of 133, below 75%.")
