"""Conservative summaries of guided practice. No inference from unseen work."""
from collections import Counter

SKILLS = {
    "pool": ("Use the clue", "Keep only outcomes that fit the information you already have."),
    "part": ("Find the overlap", "Start inside the kept group and look for the second property."),
    "number": ("Build the fraction", "Count marked outcomes over all the outcomes that survived."),
    "compare": ("Compare chances", "Check how often each bag is chosen before counting its red paths."),
}
TOPIC = {"dice":"Dice", "cards":"Cards", "bags":"Two bags"}
STATUS = {"new":"No attempts yet", "retry":"Revisit", "corrected":"Corrected",
          "guided":"Solved with a cue", "first":"First try", "worked":"Worked example"}


def observe(ex, action, attempts, checks, phase, before):
    """Only the primary answer, an explicit demonstration or a changed-mix prediction counts."""
    if action in ("select", "fraction"):
        last = attempts[-1]
        correct = last["criteria"][phase]
        help_level = last["criterion_help"]
    elif action == "predict_mix":
        phase = "compare"
        correct = checks[-1]["correct"]
        help_level = before
    elif action == "show":
        correct, help_level = None, 4
    else:
        return None
    return dict(skill=phase, topic=ex.name, task=ex.task, correct=correct, help=help_level,
                followup=ex.followup.get(phase))


def report(history, boards):
    """Group retries by task and skill. Later cues never change the first submission."""
    rows = []
    for skill, (title, _) in SKILLS.items():
        records = [item for item in history if item["skill"] == skill]
        latest = records[-1] if records else None
        tasks = Counter(r["task"] for r in records if r["correct"] is not None)
        status = "new"
        if latest:
            if latest["correct"] is None:
                status = "worked"
            elif not latest["correct"]:
                status = "retry"
            elif tasks[latest["task"]] > 1:
                status = "corrected"
            else:
                status = "guided" if latest["help"] else "first"
        rows.append(dict(skill=skill, title=title, status=status, label=STATUS[status],
                         rounds=len(tasks), topic=latest["topic"] if latest else None))

    # Unresolved work takes priority. Then revisit a supported step in a fresh setting.
    if not history:
        return dict(rows=rows, next=None)
    order = ["retry","worked","corrected","guided","new","first"]
    chosen = min(rows, key=lambda r: order.index(r["status"]))
    if chosen["status"]=="first":
        # Rotate to the skill practised least recently when all four succeeded.
        recent = {item["skill"]:i for i,item in enumerate(history)}
        chosen = min(rows, key=lambda r: recent[r["skill"]])
    skill, previous = chosen["skill"], chosen["topic"]
    if skill=="compare":
        topic = "bags"
    elif previous and previous in boards and boards[previous].phase==skill and chosen["status"]=="retry":
        topic = previous
    else:
        topics = list(TOPIC)
        index = (topics.index(previous or history[-1]["topic"])+1) % len(topics)
        choices = topics[index:]+topics[:index]
        topic = next((n for n in choices if n not in boards or boards[n].phase=="done"), choices[0])
    resume = topic in boards and boards[topic].phase!="done"
    focus = ""
    if skill=="compare" and topic in boards and boards[topic].offer_prediction:
        resume=True
        reason = "Predict what changes when each bag gets five tickets."
    elif resume:
        skill = boards[topic].phase
        reason = "Continue your unfinished step. Your submitted work is still on the board."
    elif skill=="compare" and chosen["status"]=="new":
        skill="pool"
        reason = "Start with the red draws. Then predict how the chance changes with a new ticket mix."
    elif chosen["status"]=="new":
        reason = "Try this step for the first time."
    elif skill=="compare":
        reason = "Try a different ticket mix and compare the red paths."
    elif chosen["status"]=="first":
        reason = "You got this on your first try. Try it in another setting."
    else:
        observation = next(r for r in reversed(history) if r["skill"]==skill)
        reason = {
            "corrected": f"You corrected this step in {TOPIC[previous]}. Try it again on a fresh board.",
            "worked": f"You saw this step worked out in {TOPIC[previous]}. Try building it yourself.",
            "guided": f"You used a cue in {TOPIC[previous]}. Try the same step before asking for help.",
        }.get(chosen["status"], "Practise this step again before moving on.")
        followup = observation.get("followup")
        if skill=="number" and followup and followup["kind"]=="count":
            if followup["correct"]:
                reason = "You counted the surviving group correctly. Practise turning the counts into a fraction."
                focus = "Try the original counts first. Simplify only after writing the fraction."
            else:
                reason = "The surviving count needed a second look. Practise finding the denominator."
                focus = "Count every survivor, including the unmarked ones, for the bottom of the fraction."
    return dict(rows=rows, next=dict(topic=topic, skill=skill, resume=resume, reason=reason, focus=focus,
                                      title=SKILLS[skill][0], context=TOPIC[topic]))
