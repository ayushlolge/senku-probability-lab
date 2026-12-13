# Senku Probability Lab · First lesson build

Run with Python 3.11+ and a current desktop browser. No pip packages or keys are required. Extract the entire ZIP and double-click Start_Senku.cmd on Windows. Alternatively run `python server.py --open` in this directory. If your browser does not open, visit http://127.0.0.1:8765/lesson while the console stays open. Stop with Ctrl+C. If port 8765 is occupied, close the previous instance first.

Select Sound on for optional browser speech. Run the detector, select either fraction slot and click group cards to add or remove them. Choose both slots before submitting. Unsaved changes reset on refresh. The browser session cookie lets the server restore committed turns while the same server process runs. Closing it loses all history.

## Developer walkthrough

- Put Detected fraud and False alert on the bottom. Put False alert on top. Confirm that choice and double false alarms. The two counts that initially matched now differ. The review compares 99 and 198.
- Retry with Detected fraud on top instead. Enter 99% to trigger a calculation hint, then enter 99/198.
- Put Detected fraud and Missed fraud on the bottom to see the reversed-condition probe. Request a worked explanation at any time.

## Scope and validation

This is a standalone implementation from the specification. The A03/A04 archive was unavailable. The Python standard library provides temporary local transport. The lesson uses a single browser session with GET /api/session and POST /api/turns, not the final FastAPI contract. No persistent learner profile, open conversation, microphone, protected assessment or AI service. This is guided practice on one fixed problem. A retry is not an independent test.

Run `python -m unittest -v` for exact lesson paths and in-memory HTTP request tests. Optional `python browser_check.py` exercises the real UI against a recorded Python path in headless Chrome. Pass a Chrome executable path if needed. Browser launch and live loopback were blocked during development. Check the actual layout, connection and speech locally before treating this as browser-verified.
