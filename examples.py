"""Small, exact conditional-probability worlds for the main lesson."""
from dataclasses import dataclass, field
from fractions import Fraction
from hashlib import sha256
from uuid import uuid4

from lesson import Lesson, Problem, probability, require
from tutor import explain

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
        return {"pool":["select","show"],"part":["select","show"],
                "number":["fraction","show"],"done":["reverse","repeat_case"] +
                (["tickets"] if self.name=="bags" and not self.reverse else [])}[self.phase]+["ask"]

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
        return dict(session_id=session.sid,revision=session.revision,task_id=self.task,
                    snapshot_id="snap_"+sha256(tag.encode()).hexdigest(),topic=self.name,
                    phase=self.phase,allowed=self.legal()+["topic"],ids=ids,
                    clue=a,goal=b,pool=self.pool,part=self.part,weights=self.weights(),
                    tickets=self.tickets, reverse=self.reverse, assisted=bool(self.help_level),
                    turn=(self.note+" "+prompt).strip(),result=result)

    def finish(self):
        ids,_,_,target,_,hit=self.sets()
        self.pool=[i for i in ids if i in target]
        self.part=[i for i in ids if i in hit]
        self.phase="done"

    def act(self,session,e):
        kind=e["type"]
        if kind in ("show","repeat_case","reverse"):
            require(e,"type")
            if kind=="show":
                self.help_level=4
                self.note="Let’s count them together."
                self.finish()
            else:
                session.example=Example(self.name, self.reverse ^ (kind=="reverse"), self.tickets)
            return
        require(e,"type","value")
        value=e["value"]
        if kind=="tickets":
            if type(value) is not int or value not in (1,3,5,9):
                raise Problem("Choose an available ticket mix.")
            self.tickets=value
            self.note=""
            return
        ids,a,b,target,other,hit=self.sets()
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
            if first and pick==other:
                cue=f"That group answers the reverse question. Which fact did we already know?"
            elif first and pick==hit:
                cue="You used both clues at once. For now, ignore the second one."
            elif self.name=="dice" and any(x[::-1] in expected-pick for x in pick):
                cue="Try swapping the dice. A green 2 with a gold 6 is different from a green 6 with a gold 2."
            elif self.name=="cards" and first and not self.reverse and any(x[1]=="A" for x in pick):
                cue="An ace has no face. Look for jacks, queens and kings in every suit."
            elif pick-expected:
                cue="Something you kept doesn’t fit. Check each selected group against the clue."
            else:
                cue="There’s more than one way to satisfy that clue. Look for another match."
        else:
            chosen=str(probability(value))
            q=Fraction(chosen)
            n,d=self.size(hit),self.size(target)
            good=q==Fraction(n,d)
            if q==Fraction(n,self.size(ids)):
                cue="You counted the whole starting set. Which outcomes survived the first clue?"
            elif self.name=="bags" and q==Fraction(len(hit),len(target)):
                cue="The groups can have different weights. Count the paths, not just the boxes."
            else:
                cue="Your selections are right. Put the marked count over the count that survived the first clue."
        session.attempts.append(dict(task=self.task,kind=self.name+"_"+self.phase,value=chosen,
                                     criteria={self.phase:good},revision=session.revision,
                                     help_before=self.help_level,reverse=self.reverse,tickets=self.tickets))
        if good:
            self.note=""
            if self.phase=="number":
                self.finish()
            else:
                self.phase="part" if self.phase=="pool" else "number"
        elif self.probes>=2:
            self.help_level=4
            self.note="Here’s the worked example."
            self.finish()
        else:
            self.note=cue
            self.probes+=1
            self.help_level=2


class Studio(Lesson):
    """Keep the optional detector and its in-progress task when changing examples."""
    def __init__(self):
        super().__init__()
        self.example = Example("dice")
        self.saved = {"dice":self.example}
        self.questions = []

    def legal(self):
        if self.example:
            return self.example.legal()+["topic"]
        return super().legal()+["topic"]

    def public(self):
        if self.example:
            return self.example.public(self)
        return dict(super().public(), topic="detector")

    def step(self,e):
        if e["type"]=="topic":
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
                ex.help_level = max(ex.help_level, reply["level"])
            self.questions.append(dict(task=ex.task, phase=ex.phase, revision=self.revision,
                                       intent=reply["intent"], level=reply["level"], target=e["target"]))
            return reply
        elif self.example:
            self.example.act(self,e)
        else:
            super().step(e)
