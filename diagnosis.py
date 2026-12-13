"""Small, ungraded checks inside a guided example. Keep the grading key private."""
from dataclasses import dataclass
import re

from lesson import Problem


@dataclass(frozen=True)
class Check:
    kind: str
    question: str
    tiles: tuple = ()

    def public(self):
        return dict(mode="tiles" if self.tiles else "count", tiles=self.tiles)


def choose_check(ex):
    ids, clue, goal, pool, other, hit = ex.sets()
    if ex.phase == "number":
        unit = {"dice":"rolls", "cards":"cards", "bags":"ticket and ball paths"}[ex.name]
        if ex.probes:
            return Check("marked", f"Let's look at the top of your fraction. How many {unit} did you mark before simplifying?")
        return Check("count", f"Your groups fit. Before simplifying, how many {unit} survived the first clue? "
                     "Include the unmarked ones too.")

    first = ex.phase == "pool"
    chosen = set(ex.pool if first else ex.part)
    expected = pool if first else hit
    eligible = [i for i in ids if first or i in pool]
    extra, missed = chosen - expected, expected - chosen
    disputed = next(i for i in eligible if i in (extra or missed))
    kind = "membership"
    prompt = "Let's check a smaller group."
    sample = [disputed]
    if first and chosen in (other, hit):
        kind = "direction"
        prompt = "Let's separate what we know from what we're trying to find."
        sample = [next(i for i in ids if i in group) for group in (pool-other, hit, other-pool)]
    elif ex.name == "dice" and not extra and any(i[::-1] in missed for i in chosen):
        kind = "order"
        prompt = "Try swapping the green and gold dice."
        roll = next(i for i in eligible if i in chosen and i[::-1] in missed)
        sample = [roll, roll[::-1]]
    elif ex.name == "cards" and first and not ex.reverse and any(i[1:]=="A" for i in extra):
        kind = "faces"
        prompt = "Compare the ace with two cards of the same suit."
        suit = next(i[0] for i in ids if i in extra and i[1:]=="A")
        sample = [suit+"A", suit+"J", suit+"10"]
    # Include contrasting outcomes. Present them in board order, never by correctness.
    for group in (expected, set(eligible)-expected, set(eligible)):
        if len(sample) < 3 and (len(group)==len(eligible) or not group.intersection(sample)):
            item = next((i for i in eligible if i in group and i not in sample), None)
            if item:
                sample.append(item)
    tiles = tuple(i for i in eligible if i in sample)
    if ex.probes:
        # Ask for an exclusion on a second pass instead of repeating the same prompt.
        test = clue if first else goal
        return Check("exclude", f"Let's turn the test around. Which of these fail the test that {test}? "
                     "Select only the ones to leave out.", tiles)
    rule = f"could still happen if we know {clue}" if first else f"also fit the goal that {goal}"
    return Check(kind, f"{prompt} Which of these {rule}? Select every match.", tiles)


def evaluate(ex, check, value):
    """Return validated observation, feedback and a visual to replay on the board."""
    _, clue, goal, pool, _, hit = ex.sets()
    if check.kind in ("count","marked"):
        if type(value) is not str or not re.fullmatch(r"[0-9]{1,3}", value):
            raise Problem("Enter a whole number from 0 to 999.")
        marked = check.kind == "marked"
        total = ex.size(hit if marked else pool)
        correct = int(value) == total
        if marked:
            message = ("Yes. " if correct else "Look at the green dots. ") + (
                f"The marked count is {total}. Place it above the whole surviving group and try your fraction again.")
        elif correct:
            message = f"Yes. Keep {total} on the bottom for now. Count the marked part again before simplifying."
        elif ex.name == "bags":
            message = f"Each box can hold many paths. Add the two surviving path counts to get {total} on the bottom."
        else:
            message = f"Trace the outlined group. It includes the marked and unmarked outcomes. Together they make {total}."
        return int(value), correct, message, dict(mode="count", tiles=ex.part if marked else ex.pool,
                                                  show_part=marked or correct)

    if (type(value) is not list or len(value)>len(check.tiles)
            or any(type(i) is not str or i not in check.tiles for i in value)
            or len(set(value)) != len(value)):
        raise Problem("Use only the outcomes in the quick check.")
    selected = [i for i in check.tiles if i in value]
    first = ex.phase == "pool"
    matches = [i for i in check.tiles if i in (pool if first else hit)]
    answer = [i for i in check.tiles if i not in matches] if check.kind=="exclude" else matches
    correct = selected == answer
    if correct:
        message = ("Yes. You found everything to leave out." if check.kind=="exclude"
                   else "Yes. You found every match in this small group.")
        message += " Revisit the outlined tiles in your original selection."
        tiles = [i for i in check.tiles if (i in matches) != (i in (ex.pool if first else ex.part))]
    else:
        rule = clue if first else goal
        why = {
            "order":"Swapping two different numbers changes the colour showing each number. Count the two rolls separately.",
            "faces":"The jack shows a person. The ace and ten do not. Only jacks, queens and kings are face cards.",
            "direction":f"For the first step we only know {clue}. Save the question of whether {goal} for later.",
            "membership":f"Test each outlined outcome against one fact at a time. Here the test is whether {rule}.",
            "exclude":f"The tiles labelled Out fail the test that {rule}. Leave those out of your selection.",
        }
        message = why[check.kind] + " Now edit your selection on the board."
        tiles = list(check.tiles)
    return selected, correct, message, dict(mode="tiles", tiles=tiles, matches=matches, sample=check.tiles)
