# Senku Probability Lab

## Product and engineering blueprint · Revision 3 · 13 December 2026

Proposed working plan for Ayush and the next developer. The attached Master Project Context remains the historical record. This revision keeps D01–D07 and changes the delivery order. The A03/A04 inventory and 38 passing tests are reported in that handoff. The archive was unavailable for direct inspection. Verify the baseline before editing. No new functionality or learning outcomes are claimed here.

## 1. What we are trying to prove

An undergraduate who initially confuses two conditional probabilities can later identify the relevant population, construct the fraction and explain the choice in an unfamiliar setting without Senku's help.

The important product decision is what Senku does in the few seconds after an unexpected action. A student might select a group to explore it, to answer a question, or because they misunderstood a control. If the system treats every click as an answer, curiosity will produce a misleading learner profile. If it displays the result as soon as a group is selected, it loses the chance to see the learner's reasoning. Solve both problems before adding more content.

The first release should feel like sharing a desk with a teacher. The learner controls the experiment. Senku can refer to exactly what is on the desk, ask one useful question, make a visible change and hand control back. The learner can interrupt, request a demonstration, disagree or skip familiar material.

**First decision gate.** Can two learners who both say “99%” receive different, justified help and then solve a new problem independently? If the system always delivers the same explanation, the central product risk remains.

## 2. One conversation to build first

Use the existing synthetic detector. Of 10,000 transactions, 1% are fraudulent. The detector flags 99% of fraud and 1% of legitimate transactions. Present these as model assumptions. Keep derived results hidden during prediction.

| Moment | What happens on the shared board | What Senku learns |
|---|---|---|
| Open | “A transaction was flagged. Would you bet that it’s fraudulent?” Learner can estimate, run the investigation or ask for a worked example. | An estimate is a starting point. Skipping is allowed. |
| Predict | Learner says “99%.” Senku reflects the estimate without grading it. | Multiple explanations remain plausible. |
| Investigate | Run the detector. Reveal the four labelled outcome groups with expected counts. “Build the pool you’d draw from if all you knew was that it was flagged.” | Counts are now supplied. Choosing the pool remains observable if the board has not preselected it. |
| Commit | Learner places groups in a tray and presses “Use this pool” or confirms an equivalent voice command. A separate marker picks the cases of interest. Either construction order works. | Capture each committed set before any correction. |
| Probe | Learner chose the 99 detected frauds and one missed fraud. “Point to one transaction in your pool that never triggered an alert.” | Finding the miss and revising differs from insisting all frauds belong. The probe itself supplies a cue. |
| Teach if needed | Pin the learner's pool. Beside it, gather all alerts. Keep the 99 detected frauds stationary. Exchange one missed fraud for 99 legitimate alerts. | The change in denominator is visible. Mark the supplied construction as assisted. |
| Return control | “Now ask the reverse question. Which group would you draw from?” Learner rebuilds the pool and narrates the change. | A supported reconstruction checks understanding in the moment. |
| Contrast | Lock the detector settings. Ask for a prediction before moving prevalence from 1% to 10%. Then show both populations. | Record direction separately from the explanation of why the pool changes. |
| Fade | Give a new case with a blank workspace. Let the learner choose counts, a table or a fraction. | Record what they can construct after cues disappear. |
| Transfer | Later, supply an unfamiliar rate-only case with no suggested population and a second task changing the conditioning event or representation. | Independent evidence is possible only if the tasks were unseen and help was absent. |

**The mathematical reveal.** In the first world, the same 99 cases support 99/100 for flagged given fraud and 99/198 for fraud given flagged. In the second world, 990 true alerts and 90 false alerts give 990/1,080 = 11/12. The detector has identical settings throughout. Ask the learner to explain how the pool changed before displaying the general formula.

**A trap in our own example.** At 1%, the true-alert and false-alert counts are both 99. A learner selecting the wrong numerator can still get 50%. Grade semantic group identity separately from arithmetic. Include an asymmetric follow-up where the two counts differ. Keep this collision as a permanent regression case.

## 3. How the tutor decides

Use the smallest question that separates plausible explanations. The following are example decisions, never permanent student labels.

| Committed observation | Next move | What changes the route |
|---|---|---|
| 99% with the fraud pool | Ask for pools for the two reversed questions on the same board. | Repeated reversal supports a side-by-side demonstration. A self-correction earns a fresh check. |
| 99% with the correct alert pool and correct marked cases | Ask for the fraction before conversion. | Correct fraction leads to percent support. Wrong denominator leads back to how the learner counted. |
| Only true alerts in the pool | Ask whether an alert can come from a legitimate transaction. | If yes, let the learner add it. Otherwise trace the false-alert path. |
| All four groups in the pool | Ask which cases could still be present after seeing an alert. | Demonstrate filtering if the full population persists. |
| Correct pool but both alert groups marked as fraud | Ask which cases meet both descriptions. | Isolate the intersection. Preserve credit for the pool. |
| Predicts no change when prevalence rises | Ask which source produces false alerts and how many such cases they expect. | Distinguish a belief about detector accuracy from a counting slip. Compare both worlds if needed. |
| Bare 99, accidental click, speech mismatch or ambiguous wording | Clarify units, undo the draft or offer a text table. | Record interface trouble separately. Award no negative math evidence. |
| Correct pool, intersection, ratio and explanation | Offer a fresh challenge immediately. | Skip the demonstration. A correct number alone still leaves reasoning unknown. |

Stop after two diagnostic probes per unresolved episode. Switching input methods does not reset the budget. If still uncertain, say what remains unclear and offer a worked step. A direct request for teaching takes precedence. If the learner says “I meant something else,” show the interpreted selection and let them correct it. Keep the original event and supersede any disputed inference.

## 4. Conversation and visual design

Keep one central board, one short tutor turn and one obvious way to act. Use the existing detector and trays first. A learner can inspect a group, pin it, compare it, ask “Why this one?” or commit it. Inspection and dragging are drafts. A commitment is explicit. Never require an additional form after an equivalent board action.

Resolve “this” against the selected group, world and turn. With two candidate groups, ask which one. A question pauses the current task. Preserve the draft, answer with a reviewed fact or demonstrate on the pinned board, then return to the unfinished action. If an explanation gives away a criterion, offer a fresh chance to do it independently. Unsupported questions receive an honest limitation and a relevant available action.

Speaker stays enabled until muted. Stop interrupts the current utterance. Repeat uses only the current authorized turn. Cancel queued speech on state changes. Keep microphone input push-to-talk with editable confirmation. Never submit a mathematical answer on uncertain transcription. Speech, keyboard and touch should produce identical semantic actions.

Use exact labels and an accessible table alongside schematic paths. A normalized tray always states its new population and scale. Never enlarge rare groups in a proportional overview. Distinguish expected counts from random samples. Provide reduced motion, keyboard focus and text equivalents. At narrow widths stack comparisons and retain the pinned label. Test on a real phone and test audio on a real device.

## 5. What Senku remembers

Track four skills separately — condition, intersection, computation and comparison. Keep explanation evidence linked to each skill. A record carries task family and version, context, representation, world, criterion, response, validity, first attempt, help received before commitment, timestamp and evidence source. Preserve later corrections alongside first attempts.

| Evidence | What the learner sees | Next decision |
|---|---|---|
| Correct number with no observable reasoning | “Your answer matches. I still need to see how you chose the group.” | Invite a construction. |
| Correct construction after a highlight | “You built the alert pool with a cue.” | Fade the cue on a fresh case. |
| Independent construction, conversion error | “You chose the right cases. Let’s work on converting the fraction.” | Keep set evidence. Offer arithmetic support. |
| Success in a new setting | “You used the same idea in a new setting.” | Schedule a delayed check. |
| Later contradictory evidence | “Let’s check which group the question starts from.” | Reopen the specific skill and retain both observations. |

H0 means no mathematical help, H1 a conceptual prompt, H2 a targeted cue, H3 a worked step and H4 a solution. Tag each delivered fact, visual, spoken turn and hint with affected criteria. Track the highest level per criterion and the sequence of disclosures. A screen reader reading the original question adds no help. A spoken explanation identifying the denominator does. Record authorized exposure conservatively if delivery is uncertain. Never retroactively downgrade an earlier independent commitment.

Open prose can inform a follow-up. For automated conceptual credit, use a verifiable construction or structured relationship. Keep explanation quality pending human review when its meaning is uncertain. For the pilot, a reviewer checks whether the learner names the conditioning group, identifies the overlap and explains why the other cases are excluded. Record each separately. Do not infer durable mastery from a single session.

## 6. Engineering plan

Keep one local FastAPI worker, Pydantic contracts, Fraction arithmetic, current JavaScript/SVG/Canvas and browser speech. Start with an in-memory session store. Add SQLite behind the same interface. Preserve the existing teaching sandbox and archived A00 as references. Keep answer-bearing sandbox responses out of the lesson client. Verify actual module names against the archive first.

| Proposed boundary | Responsibility | Must never do |
|---|---|---|
| Typed Bayes tasks | Define givens, target, condition, legal actions, exact grader, disclosure tags and fresh variants. | Infer understanding from equal numeric results. |
| Session reducer | Apply one validated event to the current task, capture attempts, select the next move and produce a new state. | Accept the browser's grade, phase or help level. |
| Tutor policy | Select a reviewed question, visual change, explanation or retry based on evidence. | Treat an unsupported diagnosis as fact. |
| Public projection | Construct one allowlisted response for the board, text, accessibility tree and speech. | Send private fields and hide them with CSS. |
| Store | Bind task, immutable world, revision, exposures and event receipts to one session. | Commit a partial turn or duplicate evidence on retry. |

### Proposed turn contract

Create a lesson session and return its first public view. A committed turn carries session ID, unique event ID, expected revision, task instance ID, world snapshot ID, slot, action kind and a bounded typed payload. The action can submit a set, ratio or prediction, request help, ask about an object, confirm an interpretation or leave a check. Keep preview actions local unless they reveal content.

1. Under the session lock, return the stored receipt for an identical retry. Reject reuse of an ID with different content. Reject stale or foreign tasks, slots and snapshots without scoring.
2. Validate syntax and units. For malformed input, clarify without consuming a scored attempt. Preserve the first valid commitment before returning feedback.
3. Grade the relevant criteria with exact math. Record observations separately from diagnostic hypotheses. Select one permitted move and its disclosure tags.
4. Build the public view from permitted givens, learner-owned work and authorized facts. Bind every overlay to its slot and snapshot. Include the next legal actions and the new revision.
5. Save the event, attempt, evidence, resulting state and receipt together. On conflict, reload the current view. Never silently resubmit a learner's old choice against a changed board.

At A07 use the planned sessions, events, attempts, evidence and model_calls tables. Store the receipt with the event. Keep transactions short and model calls outside them. Recheck revision before applying a delayed response. Default to local data, no raw audio retention and no provider access during independent checks.

### Disclosure rules to enforce immediately

| State | Public information | Withhold |
|---|---|---|
| Predict | Original givens, learner estimate | Derived counts, solved ratios, answer-bearing animation and narration |
| Construct | Authorized counts, neutral groups, learner selections | Automatic correct pool, computed target and corrective highlights before commitment |
| Teach | Reviewed explanation and bound visual changes | Unsupported claims about the learner |
| Contrast prediction | Reference result and changed input | Derived comparison until commitment or explicit help |
| Independent set | Problem givens and learner-authored work | Keys, seeds, hints, derived scenes, per-item correctness and model calls until set closes |

Check JSON, DOM, accessibility labels, canvas annotations, queued audio, replay and cached views. Entering help during an independent set closes independent status before any explanation. Retire exposed items. Local controls support honest practice and do not provide exam security.

## 7. Delivery order and acceptance

| Increment | Demonstrable result | Exit check |
|---|---|---|
| Baseline | Restore A03/A04 in one working tree. Record version and run instructions. | Reproduce reported tests or document differences. Exercise real loopback navigation, filters, voice and narrow layout. |
| A05a | One prediction and one committed pool on the existing board. | Draft exploration creates no scored events. A retry creates exactly one attempt. No early posterior in any channel. |
| A05b + A06a | Two 99% paths, one self-correction, one help detour and a fluent shortcut. | Replayed event histories produce distinct justified moves. The equal-count trap fails semantic grading correctly. |
| A06b | Contrast, fading, fresh asymmetric case, limited learner questions and a readable evidence summary. | Two-probe cap, alternate order, ambiguous units, interrupted speech and wrong-world actions all behave correctly. |
| First observation | Watch learners use the board with minimal facilitation. | Fix recurring control confusion before interpreting their errors. |
| A07 | SQLite resume and reliable turn history. | Restart, duplicate submission, conflicting tabs and interrupted writes preserve one coherent history. |
| A09 before A08 | Unseen independent set and delayed review with scripted teaching. | No premature disclosure. A reviewer can reconstruct independent versus assisted work. |
| A08 if justified | One bounded language provider for recurring questions the scripts cannot handle. | Compare against scripted turns on the same cases. Reject invalid moves, fall back on timeout and measure cost and latency. |
| A10–A11 | Reviewed usability, math, content and evaluation report. | Publish known failures and decide whether to expand, revise or stop. |

**Why move A09 forward?** We need a way to measure whether a more fluent tutor improves independent reasoning. Establish that measurement before paying for language generation. Begin collecting unsupported question categories during A06 with consent. If questions routinely block the investigation, prioritize those examples for A08.

## 8. Pilot and decision rules

Start with five consenting adult learners as a proposed usability round. Include a beginner and someone comfortable with probability. Record only consented observations. Ask each learner to think aloud. Avoid teaching them the controls during the first attempt. If stuck, record the blocker before helping.

1. Begin with a short unfamiliar baseline. Ask the learner to explain what they are counting. Keep it separate from later forms.
2. Observe the investigation. Note when the learner thinks a draft is final, when a tutor question changes their thinking, and when the board reveals too much.
3. Give two fresh independent tasks, one rate-only and one with changed representation or conditioning. Score the pool, intersection, calculation and explanation separately. Do not reuse examples disclosed in the handoff.
4. Invite a different short check after 48–72 hours. Record missed follow-ups as missing. Ask what the learner remembered without prompting.

Report raw counts with denominators for independent first attempts, assisted completions, delayed returns, correct numbers with incorrect reasoning, tutor interventions contradicted by review and interface blocks. Review each wrong branch against the learner's explanation. A small usability round cannot establish causal learning gains.

**Proposed stop rules.** Any leaked answer, false mathematical statement or assisted attempt counted as independent blocks release. If two learners encounter the same interaction barrier, fix it before the next round. If learners can operate the board but struggle without it, revise fading and the bridge to rates. If fluent learners sit through unnecessary explanation, shorten the route. If results remain unclear, run another observation round before expanding.

## 9. How this grows into the larger Senku vision

First reuse the same tutoring decisions on a non-detector probability problem. Then test a second concept such as independence, where a learner must decide whether conditioning changes a probability. Keep the domain-specific grader and visual transformations separate. Extract shared code only after seeing the same need twice.

Linear algebra is the later test of generality. A learner might correctly predict a transformed vector while misunderstanding the basis. The reusable pieces are the commitment, probe, visible intervention, assistance history and fresh transfer. The vector scene and mathematical checks need their own design. Delay the full 13-chapter course, general authoring language, multi-agent system and real-time voice service until the first learning loop works.

**First build ticket.** Restore the studio, run the baseline, then implement A05a. Demonstrate a learner exploring all four groups freely, committing one pool, refreshing or retrying the request within the same live session, and receiving exactly one relevant response. Show the same journey by keyboard. Inspect the public response before and after commitment. This is the smallest reviewable step toward a teacher that responds to reasoning.
