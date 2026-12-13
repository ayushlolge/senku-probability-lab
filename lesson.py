"""Server-owned, single-lesson state. Only public() crosses the wire."""
from dataclasses import dataclass, field
from fractions import Fraction as Q
from hashlib import sha256
from uuid import uuid4, UUID
import json
import re
from challenge import Challenge, ACTIONS, Problem, require

CELLS = ("tp", "fn", "fp", "tn")
POOL = {"tp", "fp"}
GOAL = {"tp"}
NAMES = dict(zip(CELLS, ("detected frauds", "missed frauds", "false alerts", "unflagged legitimate payments")))


def world(f, prevalence=1):
    n, p, s = 10000, Q(prevalence, 100), Q(99, 100)
    counts = (n*p*s, n*p*(1-s), n*(1-p)*f, n*(1-p)*(1-f))
    assert all(x.denominator == 1 for x in counts)
    return dict(zip(CELLS, map(int, counts)))


def snapshot(f, prevalence=1):
    return "snap_" + sha256(f"10000|{Q(prevalence,100)}|99/100|{f}".encode()).hexdigest()


def probability(x):
    msg = "Enter a fraction, a decimal from 0 to 1, or a percentage with the % sign."
    if type(x) is not str or len(x) > 128:
        raise Problem(msg)
    x = x.strip()
    if not re.fullmatch(r"(?:[0-9]{1,12} */ *[0-9]{1,12}|(?:[0-9]{1,12}(?:\.[0-9]{1,8})?|\.[0-9]{1,8})%?)", x):
        raise Problem(msg)
    try:
        q = Q(x.rstrip("%").replace(" ", "")) / (100 if x.endswith("%") else 1)
    except (ZeroDivisionError, ValueError):
        raise Problem(msg) from None
    if not 0 <= q <= 1:
        raise Problem(msg)
    return q


def groups(x):
    if (type(x) is not list or not 1 <= len(x) <= 4 or
            any(c not in CELLS for c in x) or len(set(x)) != len(x)):
        raise Problem("Choose at least one group in each part of the fraction.")
    return [c for c in CELLS if c in x]


@dataclass
class Lesson:
    sid: str = field(default_factory=lambda: uuid4().hex)
    revision: int = 0
    task: str = field(default_factory=lambda: uuid4().hex)
    phase: str = "predict"
    turn: str = "A payment triggered an alert. How likely is it to be fraud? Make a guess, or run the detector to investigate."
    f: Q = Q(1, 100)
    prevalence: int = 1
    attempts: list = field(default_factory=list)
    receipts: dict = field(default_factory=dict)
    rule: dict = field(default_factory=dict)
    help_level: int = 0
    probes: int = 0
    focus: list = field(default_factory=list)
    comparison: bool = False
    result: str = ""
    challenge: Challenge = field(default_factory=Challenge)

    def legal(self):
        if self.phase in ACTIONS:
            return ACTIONS[self.phase]
        return {
            "predict": ["run", "help"],
            "construct": ["commit", "help"],
            "clarify": ["confirm", "revise", "help"],
            "contrast": ["change", "help"],
            "calculate": ["answer", "help"],
            "review": ["new", "start_prior", "mission"],
            "predict_prior": ["predict_prior", "new"],
            "explore": ["set_prior", "new", "mission"],
        }[self.phase]

    def public(self):
        if self.phase in ACTIONS:
            return self.challenge.public(self)
        view = dict(session_id=self.sid, revision=self.revision, task_id=self.task,
                    snapshot_id=snapshot(self.f,self.prevalence), phase=self.phase, turn=self.turn,
                    prevalence=self.prevalence,
                    rate=int(self.f*100), allowed=self.legal(), rule=self.rule,
                    focus=self.focus, comparison=self.comparison, result=self.result,
                    assisted=bool(self.help_level))
        if self.phase != "predict":
            view["counts"] = world(self.f, self.prevalence)
        if self.comparison:
            view["before"] = world(Q(1,100))
        return view

    def apply(self, request):
        require(request, "session_id", "revision", "task_id", "snapshot_id", "event_id", "event")
        eid = request["event_id"]
        if type(eid) is not str or not re.fullmatch("[0-9a-f-]{36}", eid):
            raise Problem("Invalid event identifier.")
        try:
            UUID(eid)
        except ValueError:
            raise Problem("Invalid event identifier.") from None
        ev = request["event"]
        if type(ev) is not dict or type(ev.get("type")) is not str:
            raise Problem("Invalid action.")
        if ev["type"] == "commit":
            require(ev, "type", "pool", "part")
            ev = dict(ev, pool=groups(ev["pool"]), part=groups(ev["part"]))
            request = dict(request, event=ev)
        digest = sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
        if eid in self.receipts:
            old, view = self.receipts[eid]
            if digest != old:
                raise Problem("That event already has a different response.", 409)
            return view
        current = self.public()
        if (type(request["revision"]) is not int or
            any(request[k] != current[k] for k in ("session_id","task_id","revision","snapshot_id"))):
            raise Problem("The lesson has changed. Check the latest board.", 409)
        if ev["type"] not in self.legal():
            raise Problem("This move is unavailable here.", 403)
        if len(self.receipts) >= 500:
            raise Problem("Start a new session to continue.", 409)
        reply = self.step(ev)
        self.revision += 1
        view = self.public()
        if reply is not None:
            view["reply"] = reply
        self.receipts[eid] = (digest, view)
        return view

    def record(self, kind, value, criteria=None):
        self.attempts.append(dict(task=self.task, kind=kind, value=value, criteria=criteria,
                                  revision=self.revision, help_before=self.help_level))

    def reveal(self, message):
        c = world(self.f)
        total = c["tp"] + c["fp"]
        self.phase = "review"
        self.focus = ["tp", "fp"]
        self.result = f'{c["tp"]} / {total} = {Q(c["tp"], total)}'
        self.turn = message + " The alert pool includes detected frauds and false alerts. Only the detected frauds belong on top."

    def step(self, e):
        action = e["type"]
        if action == "mission" or (self.phase in ACTIONS and action != "new"):
            return self.challenge.step(self, e)
        if action in ("run", "answer", "change", "predict_prior", "set_prior"):
            require(e, "type", "value")
        else:
            require(e, "type", *(("pool","part") if action == "commit" else ()))
        if action == "new":
            self.prevalence = 1
            self.task = uuid4().hex
            self.phase, self.rule, self.focus = "predict", {}, []
            self.f, self.help_level, self.probes = Q(1,100), 0, 0
            self.result, self.comparison = "", False
            self.turn = "Try the same case again. Can you explain why your pool makes sense?"
        elif action == "start_prior":
            self.task = uuid4().hex
            self.f, self.prevalence = Q(1,100), 1
            self.rule, self.result, self.comparison = {}, "", False
            self.phase = "predict_prior"
            self.turn = ("Back at the original settings, half of all alerts are real. "
                         "Keep the detector fixed and raise fraud from 1% to 10%. "
                         "What share of alerts will be real now?")
        elif action in ("predict_prior", "set_prior"):
            prefix = ""
            if action == "predict_prior":
                if e["value"] != "":
                    estimate = probability(e["value"])
                    self.record("prevalence_prediction", str(estimate), {"direction":estimate > Q(1,2)})
                    if estimate == Q(1,2):
                        prefix = "You kept the share fixed. Look at how many more frauds enter the detector. "
                    elif estimate == Q(99,100):
                        prefix = "99% describes frauds caught. We’re counting real alerts among all alerts. "
                    elif estimate < Q(1,2):
                        prefix = "You expected a fall. Compare the two groups of alerts. "
                    else:
                        prefix = "You predicted the rise. "
                self.prevalence = 10
            else:
                if type(e["value"]) is not int or e["value"] not in (1,2,5,10):
                    raise Problem("Choose one of the offered fraud rates.")
                self.prevalence = e["value"]
            self.phase, self.comparison = "explore", True
            c = world(self.f, self.prevalence)
            total = c["tp"] + c["fp"]
            self.result = f'{c["tp"]} / {total} = {Q(c["tp"],total)}'
            self.turn = prefix + (f'At {self.prevalence}% fraud, {c["tp"]} real alerts share the pool with '
                                  f'{c["fp"]} false alerts. Change the fraud rate and watch the mix shift.')
        elif action == "run":
            if e["value"] != "":
                self.record("estimate", str(probability(e["value"])))
            self.phase = "construct"
            self.turn = "Build a fraction. Put every group that could trigger an alert on the bottom. Which of those payments are fraudulent? Put them on top."
        elif action == "commit":
            self.rule = dict(pool=e["pool"], part=e["part"])
            good_pool, good_part = set(e["pool"]) == POOL, set(e["part"]) == GOAL
            self.record("rule", self.rule, dict(pool=good_pool, overlap=good_part))
            if good_pool and good_part:
                self.phase = "calculate"
                self.turn = "Use the groups you chose. What fraction of all alerts are genuine frauds?"
            elif self.probes >= 2:
                self.help_level = 4
                self.reveal("Let’s walk through the pool together.")
            elif good_pool and e["part"] == ["fp"]:
                self.phase = "clarify"
                self.turn = "You chose false alerts out of all alerts. Did you mean to count legitimate payments that were flagged?"
                self.probes += 1
                self.help_level = max(1,self.help_level)
            else:
                if set(e["pool"]) == {"tp","fn"}:
                    msg = "Your pool contains every fraud. Can you spot one that never triggered an alert? Which fact did we already know?"
                elif not good_pool and ("fn" in e["pool"] or "tn" in e["pool"]):
                    msg = "One of your groups never triggered an alert. Could our flagged payment belong to it?"
                elif not good_pool:
                    msg = "Could a legitimate payment also set off the detector? Check which groups belong in the alert pool."
                else:
                    msg = "Keep your pool. Which group on top meets both conditions — fraud and an alert?"
                self.probes += 1
                self.help_level = max(2,self.help_level)
                self.turn = msg
        elif action == "confirm":
            self.phase = "contrast"
            self.turn = "Let’s keep your rule. I’ll double only the false alarm rate to 2%. What share of alerts will be genuine frauds then?"
        elif action == "revise":
            self.record("dispute", "selection correction")
            self.phase = "construct"
            self.turn = "Edit your selection. I’ll keep the first choice as a disputed attempt."
        elif action == "change":
            if e["value"] != "":
                self.record("contrast", str(probability(e["value"])))
            self.f = Q(1,50)
            self.comparison = True
            self.help_level = 4
            self.reveal("Your rule counted 99 of 198 before. Now it counts 198 of 297, or 2/3. That’s the share of false alerts. The same 99 frauds now make up just one third.")
        elif action == "answer":
            q = probability(e["value"])
            c = world(self.f)
            ok = q == Q(c["tp"], c["tp"]+c["fp"])
            self.record("number", str(q), dict(numeric=ok))
            if ok:
                self.reveal("Exactly. You chose the alert pool and found the share that was fraud.")
            elif self.probes < 2:
                self.probes += 1
                self.help_level = max(2,self.help_level)
                self.turn = "Your groups are right. Add the two counts on the bottom. Try entering the fraction directly before converting to a percentage."
            else:
                self.help_level = 4
                self.reveal("The two alert groups have equal size. Together they form the denominator.")
        elif action == "help":
            self.help_level = 4
            self.reveal("Start with the payments that triggered an alert.")
