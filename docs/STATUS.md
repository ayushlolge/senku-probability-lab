# Implementation notes · 13 December 2026

The baseline tag a05-baseline records the nine original files of the isolated A05 implementation. The previous A03/A04 archive could not be retrieved. Its 38 reported tests are separate from this repository. Changes to this working tree do not modify the archived prototypes.

## Available

- One local detector lesson, exact rational arithmetic, optional prediction and two-slot group construction.
- A bounded probe sequence for condition reversal, excluded groups, false alerts and calculation errors. The false-alert comparison doubles only the false alarm rate.
- On-demand worked answer, speech output when supported, disputed selection history, per-session revisions and idempotent retries.
- In-memory HTTP service with GET /api/session and POST /api/turns. The complete lesson.v1 contract remains proposed.

## Environment and verification

Python 3.13 and a project-local environment are available. Running the current lesson requires no package download. Public package lookup failed DNS resolution in the development environment, so the proposed FastAPI migration is deferred. Avoid adding unused dependencies. Revisit it when package access works and baseline compatibility can be checked.

The nine baseline tests and two real-socket tests passed. An HTTP client launched as a child of the local server test also reached /lesson. A client in a separate managed tool session timed out. Chrome crashed during headless startup and Edge returned no DOM in this environment. The visual layout, touch and audio remain unverified. Run Test_Senku.cmd outside the managed environment for browser verification. The Python tests and Node replay do not establish browser usability.

## Next development targets

1. Demonstrate the two 50% routes and the calculation-only path on a real device. Check focus, scrolling, stop and replay.
2. Add the prevalence-only contrast and the false-alarm design challenge with labelled scales. Keep exploration distinct from evidence.
3. Add a fresh asymmetric practice problem, help provenance and a learner-facing review. Verify against the V4 acceptance matrix.
4. Test with learners before interpreting repeated interaction errors as mathematics. Introduce durable storage and independent tasks before evaluating a language provider.

No real-time conversation, microphone recognition, long-term learning profile or protected assessment is implemented yet.
