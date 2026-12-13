"""Reviewed, local explanations. Only public board facts enter the wording."""
import re

from lesson import Problem, require


def explain(example, event):
    require(event, "type", "text", "target")
    text, tile = event["text"], event["target"]
    ids, clue, goal, kept, _, _ = example.sets()
    if type(text) is not str or not text.strip() or len(text) > 240:
        raise Problem("Ask a question in 1 to 240 characters.")
    if tile is not None and (type(tile) is not str or tile not in ids):
        raise Problem("Point to an outcome on this board.")
    words = set(re.findall(r"[a-z0-9]+", text.lower()))
    topic = example.name
    stage = example.phase
    unit = {"dice":"rolls", "cards":"cards", "bags":"ticket and ball pairs"}[topic]

    def reply(intent, message, level=1, focus=(), follow=None):
        return dict(intent=intent, message=message, level=level, focus=list(focus), follow=follow)

    if words & {"reverse", "reversed", "flip", "opposite"}:
        return reply("reverse", f"Right now we know {clue}. Reverse the question and we would know {goal} instead. "
                     "The overlap stays the same. Would you still be counting out of the same group?")
    pair = None
    if topic == "dice":
        pairs = re.findall(r"(?<![0-9])([1-6])\s*[, +]\s*([1-6])(?![0-9])", text)
        if pairs and all(p in (pairs[0], pairs[0][::-1]) for p in pairs):
            pair = "".join(pairs[0])
    if topic == "dice" and words & {"double", "doubles"}:
        candidate = pair or tile or "44"
        die = candidate[0] if candidate[0] == candidate[1] else "4"
        return reply("doubles", f"Both dice show {die}. Swap their colours and you still see exactly the same roll. "
                     "There is only one tile for it. What changes if the numbers differ?", 2, [die*2],
                     "Why does order matter?")
    if topic == "dice" and words & {"even", "odd", "parity"} and not words & {"given", "denominator", "bottom"}:
        return reply("even", "Both rolls total eight. Look at each die on its own. "
                     "2 and 6 are each divisible by two, while 3 and 5 are both odd. "
                     "Does an even total guarantee two even dice?", 2, ["26","35"], "What about doubles?")
    whole = {"dice":"36", "cards":"52", "bags":"100"}[topic]
    if (words & {"denominator", "bottom", "given", "clue", "keep", "kept", "condition", "conditional", "pool"}
            or whole in words and words & {"not", "all", "instead", "use"} and "paths" not in words):
        if stage == "pool":
            return reply("pool", f"Imagine I already saw the outcome and told you {clue}. "
                         f"Could a result that breaks that clue still be mine? Keep only the {unit} I could have seen.",
                         follow="What goes on top?")
        return reply("pool", f"We know {clue}. The {example.size(kept)} surviving {unit} are now our whole group. "
                     "That count goes on the bottom. What would you include by mistake if you counted everything?",
                     2, example.pool, "What goes on top?")
    if words & {"numerator", "top", "mark", "marked", "overlap", "fraction"}:
        return reply("part", f"Start inside the group where {clue}. For each of those {unit}, check one more thing. "
                     f"Is it also true that {goal}? Count those matches on top and all the survivors on the bottom.")
    if topic == "dice" and (words & {"order", "swap", "swapped", "twice", "different", "36", "pairs", "same"} or pair):
        a, b = pair or tile or "26"
        if a == b:
            return reply("order", f"Both dice show {a}. Swap their colours and you still see exactly the same roll. "
                         "There is only one tile for it. What changes if the numbers differ?", 2, [a+b],
                         "What does even mean?")
        return reply("order", f"Green {a} and gold {b} give the same sum as green {b} and gold {a}. "
                     "But look at the green die. It shows a different number in each roll. "
                     "Each of its 6 values can pair with 6 gold values, giving 36 rolls.", 2, [a+b, b+a],
                     "What about doubles?")
    if topic == "cards" and words & {"suit","suits","heart","hearts","red"} and not words & {"ace","aces","face","faces"}:
        return reply("suits", "These two queens are both red. Only one has a heart symbol. "
                     "A suit is the symbol on the card. Could a red card belong to another suit?",
                     2, ["HQ","DQ"], "Is an ace a face card?")
    if topic == "cards" and words & {"ace", "aces", "face", "faces", "jack", "queen", "king"}:
        suit = (tile or "H")[0]
        return reply("faces", "Face cards show a person. Compare the ace with the jack, queen and king in one suit. "
                     "An ace can rank high in a game and still have no face. Which ranks would you look for in another suit?",
                     2, [suit+r for r in ("A","J","Q","K")], "Are all red cards hearts?")
    if topic == "bags" and words & {"compare", "equal", "equally"}:
        weights = example.weights()
        relation = "the same" if weights["ar"] == weights["br"] else "different"
        return reply("compare", f"Red can come from either bag. A gives {weights['ar']} red paths and B gives "
                     f"{weights['br']} red paths. The boxes are the same size on screen, but their chances can differ. "
                     f"With this ticket mix their chances are {relation}.", 2, ["ar", "br"], "How do paths work?")
    if topic == "bags" and words & {"tickets", "ticket", "paths", "path", "weights", "weight", "100", "likely", "boxes"}:
        case = tile or "ar"
        bag, color = case
        n = example.tickets if bag == "a" else 10-example.tickets
        count = example.weights()[case]
        return reply("paths", f"Each of 10 tickets can pair with 10 balls, making 100 equally likely paths. "
                     f"For bag {bag.upper()}, multiply {n} ticket{'s' if n != 1 else ''} by "
                     f"{count//n} {'red' if color=='r' else 'blue'} ball{'s' if count//n != 1 else ''}. "
                     f"That box represents {count} path{'s' if count != 1 else ''}. What about the other colour?",
                     2, [case], "Compare the two red boxes")
    if words & {"this", "that", "here", "these", "it", "why", "explain", "count", "fits", "fit"} and words <= {
        "this", "that", "here", "these", "it", "why", "explain", "count", "counts", "fits", "fit", "does",
        "is", "one", "tile", "roll", "card", "box", "please", "me", "about", "what", "how", "can", "you",
        "included", "excluded", "should", "i", "in", "out", "the", "not", "doesn", "t", "do", "we", "outcome"
    }:
        if tile is None:
            return reply("point", "Which outcome do you mean? Tap it on the board and we'll check it together.", 0)
        if topic == "dice":
            x, y = map(int, tile)
            fact = f"Green {x} plus gold {y} makes {x+y}. " + (
                "Both dice are even." if x%2 == y%2 == 0 else "At least one die is odd.")
        elif topic == "cards":
            rank = tile[1:]
            label = {"J":"jack", "Q":"queen", "K":"king", "A":"ace"}.get(rank, rank)
            suit = dict(H="hearts", S="spades", D="diamonds", C="clubs")[tile[0]]
            fact = f"The {label} of {suit} " + ("is" if rank in ("J","Q","K") else "isn't") + " a face card."
        else:
            fact = f"This is a {'red' if tile[1]=='r' else 'blue'} ball from bag {tile[0].upper()}."
        if tile not in kept:
            cue = f"It falls outside our first clue that {clue}. Could it still be the outcome we saw?"
        elif stage == "pool":
            cue = f"It fits the first clue that {clue}. Which other outcomes pass that same test?"
        else:
            cue = f"It survived our first clue. Now check whether {goal}."
        return reply("inspect", f"{fact} {cue}", 2, [tile])
    return reply("clarify", "I can help with this board. Try asking about the clue, the fraction or a specific outcome.", 0)
