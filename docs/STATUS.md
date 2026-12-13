# Implementation notes · 13 December 2026

The baseline tag a05-baseline records the nine original files of the isolated A05 implementation. The previous A03/A04 archive could not be retrieved. Its 38 reported tests are separate from this repository. Changes to this working tree do not modify the archived prototypes.

## Available

- Dice, cards and coloured balls are the main examples. Each supports outcome selection, exact fractions and reversing the question. The detector remains an optional application.
- A bounded probe sequence for condition reversal, excluded groups, false alerts and calculation errors. The false-alert comparison doubles only the false alarm rate.
- On-demand worked answer, speech output when supported, disputed selection history, per-session revisions and idempotent retries.
- A prediction followed by a comparison of 1%, 2%, 5% and 10% fraud prevalence. The original detector settings are restored before prediction. Exploratory changes are ungraded.
- FastAPI service with GET /api/session, POST /api/turns and GET /api/v1/health. In-memory sessions, strict Pydantic envelope validation and a standard-library fallback. The complete lesson.v1 contract remains proposed.

- A 75% design challenge with 101 draft settings, an equal-share total check and four rotating camera cases. The server checks pool and overlap separately. The total check is a structured calculation, not a free-text explanation score.

## Environment and verification

Python 3.13 and the installed dependencies are in the local environment. The Windows installer reached PyPI from the normal user session. The managed shell had DNS resolution failures. The local service and browser tests run without further network downloads once installed.

All 24 Python tests and the Node replay passed. Chrome via Playwright passed both 1280×900 keyboard and 360×820 emulated touch flows over FastAPI, including dice, cards, bag weights, refresh, both contrasts, the design boundary, camera corrections and arithmetic help. Physical phone, screen reader and audio checks remain open.

## Next development targets

1. Observe the lesson on a real device. Check focus, scrolling, stop and replay.
2. Observe whether learners can explain why the boundary works after the visual disappears.
3. Add criterion-level help provenance and a learner-facing review. Verify against the V4 acceptance matrix.
4. Test with learners before interpreting repeated interaction errors as mathematics. Introduce durable storage and independent tasks before evaluating a language provider.

No real-time conversation, microphone recognition, long-term learning profile or protected assessment is implemented yet.
