"""Small, exact conditional-probability worlds for the main lesson."""
from dataclasses import dataclass, field
from fractions import Fraction
from hashlib import sha256
from uuid import uuid4

from lesson import Lesson, Problem, probability, require
from tutor import explain
from diagnosis import Check, choose_check, evaluate
from learning import SKILLS, observe, report

TOPICS = ("dice", "cards", "bags", "detector")
RANKS = tuple("A23456789") + ("10", "J", "Q", "K")
DICE = tuple(f"{i}{j}" for i in range(1,7) for j in range(1,7))
CARDS = tuple(s+r for s in "HSDC" for r in RANKS)
BAGS = ("ar","ab","br","bb")
WORLDS = {
    "dice": (DICE, "the total is 8", "both dice are even",
             {x for x in DICE if sum(map(int,x)) == 8},
             {x for x in DICE if all(int(i)%2 == 0 for i in x)}),
    "cards": (CARDS, "the card is a face card", "the card is a heart",
              {x for x in CARDS if x[1] in "JQK"}, {x for x in CARDS if x[0]=="H"}),
    "bags": (BAGS, "the ball is red", "the ball came from bag A",
             {"ar","br"}, {"ar","ab"}),
}


@dataclass
class Example:
    name: str
    reverse: bool = False
    tickets: int = 1
    task: str = field(default_factory=lambda: uuid4().hex)
    phase: str = "pool"
    pool: list = field(default_factory=list)
    part: list = field(default_factory=list)
    probes: int = 0
    help_level: int = 0
    note: str = ""
    check: Check | None = None
    guide: dict | None = None
    previous_number: str = ""
    offer_prediction: bool = False
    practice: str = ""
    skill_help: dict = field(default_factory=dict)
    followup: dict = field(default_factory=dict)

    def assist(self, level, skill=None):
        skill = skill or self.phase
        self.skill_help[skill] = max(level, self.skill_help.get(skill, 0))
        self.help_level = max(level, self.help_level)

    def focus_on(self, skill):
        self.practice = skill
        self.note = SKILLS[skill][1]
        ids, _, _, pool, _, hit = self.sets()
        if skill in ("part", "number", "compare"):
            self.pool = [i for i in ids if i in pool]
            self.phase = "part"
            self.assist(3, "pool")
        if skill in ("number", "compare"):
            self.part = [i for i in ids if i in hit]
            self.phase = "number"
            self.assist(3, "part")
        if skill == "compare":
            self.note = "With one ticket for A the chance was one half. Now A gets three tickets. What's the new chance?"
            self.tickets = 3

    def sets(self):
        ids, a, b, left, right = WORLDS[self.name]
        if self.reverse:
            a,b,left,right = b,a,right,left
        return ids,a,b,left,right,left & right

    def weights(self):
        if self.name == "bags":
            n = self.tickets
            return dict(ar=9*n, ab=n, br=10-n, bb=9*(10-n))
        return dict.fromkeys(self.sets()[0],1)

    def size(self, items):
        weights = self.weights()
        return sum(weights[i] for i in items)

    def legal(self):
        actions = {"pool":["select","show"],"part":["select","show"],
                "number":["fraction","show"],"done":["reverse","repeat_case"] +
                (["tickets"] if self.name=="bags" and not self.reverse else [])}[self.phase]+["ask"]
        if self.check:
            actions.extend(["check", "edit"])
        if self.offer_prediction:
            actions.append("predict_mix")
        return actions

    def public(self, session):
        ids,a,b,target,other,hit = self.sets()
        tag = f"{self.name}/{self.reverse}/{self.tickets}"
        prompt = {
            "pool":f"We know {a}. Keep every outcome that still fits this clue.",
            "part":f"Now which of those outcomes also fit this description — {b}?",
            "number":"What fraction of your remaining possibilities did you mark? You can use the original counts or simplify.",
            "done":f"Once we know {a}, only that group goes on the bottom. Count the cases where {b} on top."
        }[self.phase]
        if self.name == "bags" and self.phase == "number":
            prompt = "Count the equally likely paths inside your groups. What fraction of the remaining paths did you mark?"
        result = ""
        if self.phase == "done":
            n, d = self.size(hit), self.size(target)
            result = f"{n} / {d}"
            if (n,d) != (Fraction(n,d).numerator,Fraction(n,d).denominator):
                result += f" = {Fraction(n,d)}"
            if self.name=="bags" and not self.reverse:
                prompt = (f"{n} of {d} red paths come from A. Bag A has more red balls, "
                          "but how often we choose it matters too. Try changing the ticket mix.")
        turn = self.check.question if self.check else (self.note+" "+prompt).strip()
        if self.guide:
            turn = self.note
        return dict(session_id=session.sid,revision=session.revision,task_id=self.task,
                    snapshot_id="snap_"+sha256(tag.encode()).hexdigest(),topic=self.name,
                    phase=self.phase,allowed=session.legal(),ids=ids,
                    clue=a,goal=b,pool=self.pool,part=self.part,weights=self.weights(),
                    tickets=self.tickets, reverse=self.reverse, assisted=bool(self.help_level),
                    turn=turn,result=result,check=self.check.public() if self.check else None,
                    guide=self.guide,previous_number=self.previous_number,practice=self.practice)

    def clear_check(self):
        self.check = self.guide = None
        self.note = ""

    def finish(self):
        self.check = self.guide = None
        self.previous_number = ""
        ids,_,_,target,_,hit=self.sets()
        self.pool=[i for i in ids if i in target]
        self.part=[i for i in ids if i in hit]
        self.phase="done"

    def act(self,session,e):
        kind=e["type"]
        if kind=="edit":
            require(e,"type")
            self.clear_check()
            return
        if kind in ("show","repeat_case","reverse"):
            require(e,"type")
            if kind=="show":
                self.assist(4)
                self.note="Let’s count them together."
                self.finish()
            else:
                session.example=Example(self.name, self.reverse ^ (kind=="reverse"), self.tickets)
            return
        require(e,"type","value")
        value=e["value"]
        if kind=="check":
            observed, correct, message, guide = evaluate(self,self.check,value)
            self.followup[self.phase] = dict(kind=self.check.kind, correct=correct)
            session.checks.append(dict(task=self.task, phase=self.phase, kind=self.check.kind,
                                       value=observed, correct=correct, revision=session.revision,
                                       help_before=self.help_level, tiles=self.check.tiles))
            self.check = None
            self.note = message
            self.guide = guide
            if not correct:
                self.assist(3)
            return
        if kind=="predict_mix":
            prediction = probability(value)
            self.tickets = 5
            self.offer_prediction = False
            _,_,_,pool,_,hit = self.sets()
            n,d = self.size(hit), self.size(pool)
            correct = prediction == Fraction(n,d)
            session.checks.append(dict(task=self.task, phase=self.phase, kind=kind, value=str(prediction),
                                       correct=correct, revision=session.revision, tickets=self.tickets,
                                       help_before=self.help_level))
            if correct:
                self.note = "Exactly. With equal chances of choosing each bag, the red ball counts decide the split."
            elif prediction == Fraction(1,2):
                self.note = "Half worked when each bag gave 9 red paths. Now there are still two red boxes, but A gives 45 paths and B gives 5."
            else:
                self.note = "Each bag now gets five tickets. Pair each ticket with its red balls. A gives 5 times 9 red paths and B gives 5 times 1."
            self.guide = dict(mode="mix",tiles=self.pool)
            return
        if kind=="tickets":
            if type(value) is not int or value not in (1,3,5,9):
                raise Problem("Choose an available ticket mix.")
            self.tickets=value
            self.offer_prediction=False
            self.clear_check()
            return
        ids,_,_,target,_,hit=self.sets()
        if kind=="select":
            if (type(value) is not list or not 0<len(value)<=len(ids)
                or any(type(i) is not str or i not in ids for i in value)
                or len(set(value))!=len(value)):
                raise Problem("Choose at least one valid outcome.")
            pick=set(value)
            first=self.phase=="pool"
            if not first and not pick<=target:
                raise Problem("Choose from the remaining outcomes.")
            expected=target if first else hit
            good=pick==expected
            chosen=[i for i in ids if i in pick]
            if first:
                self.pool=chosen
            else:
                self.part=chosen
        else:
            chosen=str(probability(value))
            q=Fraction(chosen)
            n,d=self.size(hit),self.size(target)
            good=q==Fraction(n,d)
            self.previous_number=value.strip()
        session.attempts.append(dict(task=self.task,kind=self.name+"_"+self.phase,value=chosen,
                                     criterion_help=self.skill_help.get(self.phase,0),
                                     criteria={self.phase:good},revision=session.revision,
                                     help_before=self.help_level,reverse=self.reverse,tickets=self.tickets))
        self.clear_check()
        if good:
            self.probes=0
            if self.phase=="number":
                self.offer_prediction=self.name=="bags" and not self.reverse and self.tickets==1
                self.finish()
            else:
                self.phase="part" if self.phase=="pool" else "number"
        elif self.probes>=2:
            self.assist(4)
            self.note="Here’s the worked example."
            self.finish()
        else:
            self.check=choose_check(self)
            self.probes+=1
            self.assist(2)


class Studio(Lesson):
    """Keep the optional detector and its in-progress task when changing examples."""
    def __init__(self):
        super().__init__()
        self.example = Example("dice")
        self.saved = {"dice":self.example}
        self.questions = []
        self.checks = []
        self.history = []

    def progress(self):
        boards = self.saved.copy()
        if self.example:
            boards[self.example.name] = self.example
        return report(self.history, boards)

    def legal(self):
        if self.example:
            return self.example.legal()+["topic"]+(["target_practice"] if self.history else [])
        return super().legal()+["topic"]

    def public(self):
        if self.example:
            return dict(self.example.public(self), progress=self.progress())
        return dict(super().public(), topic="detector")

    def step(self,e):
        if e["type"]=="target_practice":
            require(e,"type")
            plan=self.progress()["next"]
            self.saved[self.example.name]=self.example
            name=plan["topic"]
            if plan["resume"]:
                self.example=self.saved[name]
            else:
                self.example=Example(name)
                self.example.focus_on(plan["skill"])
                if plan["focus"]:
                    self.example.note=plan["focus"]
                    self.example.assist(1)
        elif e["type"]=="topic":
            require(e,"type","value")
            name=e["value"]
            if name not in TOPICS:
                raise Problem("Unknown lesson.")
            if self.example:
                self.saved[self.example.name]=self.example
            self.example=None if name=="detector" else self.saved.get(name) or Example(name)
        elif e["type"] == "ask" and self.example:
            ex = self.example
            reply = explain(ex, e)
            if ex.phase != "done":
                skill = {"pool":"pool","part":"part"}.get(reply["intent"], ex.phase)
                if ex.phase=="number":
                    skill="number"
                ex.assist(reply["level"],skill)
            elif ex.offer_prediction:
                ex.assist(reply["level"],"compare")
            self.questions.append(dict(task=ex.task, phase=ex.phase, revision=self.revision,
                                       intent=reply["intent"], level=reply["level"], target=e["target"]))
            return reply
        elif self.example:
            ex = self.example
            phase, before = ex.phase, ex.skill_help.get("compare", 0)
            ex.act(self,e)
            item = observe(ex, e["type"], self.attempts, self.checks, phase, before)
            if item:
                if ex.practice == "compare" and phase=="number":
                    item["skill"] = "compare"
                self.history.append(item)
        else:
            super().step(e)
