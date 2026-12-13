# Implementation notes · 13 December 2026

The baseline tag a05-baseline records the nine original files of the isolated A05 implementation. The previous A03/A04 archive could not be retrieved. Its 38 reported tests are separate from this repository. Changes to this working tree do not modify the archived prototypes.

## Available

- Guided quick checks cover dice order, card ranks, reversed conditions, overlap, membership and arithmetic. A learner can skip, inspect a tile, ask for help or request the worked answer. After a correct check only the disputed tiles are outlined. A missed check shows the comparison and a short explanation. The learner edits the original answer.
- Each unresolved step permits up to two checks. A second check asks for exclusions or the marked count. After a third unsuccessful submission Senku works the example. A successful step resets the check budget. The server records check responses separately from submitted work and never assigns a lasting misconception label.
- When the learner solves the initial two-bag example, a voluntary prediction changes the ticket mix from 1 to 5 tickets for A. The original 1/2 stays correct for its own mix. A separate path diagram shows why the new share is 45/50.

- Ask Senku pauses dice, cards and two bags. Inspect any tile, ask a short question, use a suggested follow-up and resume the same draft. Typed input and editable, opt-in browser dictation share the same local question handling. The optional detector still uses its existing controls.
- A question uses the current task, snapshot and revision. The server returns a one-turn explanation and board highlights. It records the help level on the exercise and keeps a separate history of questions by intent. A question never consumes a grading attempt. Reloading clears the detour and unsubmitted draft.

- Dice, cards and coloured balls are the main examples. Each supports outcome selection, exact fractions and reversing the question. The detector remains an optional application.
- A bounded probe sequence for condition reversal, excluded groups, false alerts and calculation errors. The false-alert comparison doubles only the false alarm rate.
- On-demand worked answer, speech output when supported, disputed selection history, per-session revisions and idempotent retries.
- A prediction followed by a comparison of 1%, 2%, 5% and 10% fraud prevalence. The original detector settings are restored before prediction. Exploratory changes are ungraded.
- FastAPI service with GET /api/session, POST /api/turns and GET /api/v1/health. In-memory sessions, strict Pydantic envelope validation and a standard-library fallback. The complete lesson.v1 contract remains proposed.

- A 75% design challenge with 101 draft settings, an equal-share total check and four rotating camera cases. The server checks pool and overlap separately. The total check is a structured calculation, not a free-text explanation score.

## Environment and verification

Python 3.13 and the installed dependencies are in the local environment. The Windows installer reached PyPI from the normal user session. The managed shell had DNS resolution failures. The local service and browser tests run without further network downloads once installed.

All 36 Python tests and the Node replay passed. Chrome via Playwright passed both 1280x900 keyboard and 360x820 emulated touch flows over FastAPI. The checks cover quick checks, changed ticket predictions, the original lessons, tile inspection, follow-ups, draft and focus restoration, and retry after a lost reply. Simulated speech checks cover microphone denial, editable transcripts, late results, stop and replay. Physical phone, screen reader, live microphone and actual audio checks remain open.

## Next development targets

1. Observe the lesson on a real device. Check focus, scrolling, stop and replay.
2. Observe whether learners can explain why the boundary works after the visual disappears.
3. Add criterion-level help provenance and a learner-facing review. Verify against the V4 acceptance matrix.
4. Test with learners before interpreting repeated interaction errors as mathematics. Introduce durable storage and independent tasks before evaluating a language provider.

Question matching uses reviewed rules. It can miss paraphrases and does not interpret arbitrary reasoning. Open-ended dialogue, a long-term learning profile and protected assessment remain future work.
