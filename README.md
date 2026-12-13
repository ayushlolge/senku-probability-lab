# Senku Probability Lab

This folder is the working repository for the local probability tutor. Open this folder in VS Code. Work on the files here and use Git history for previous versions. The ZIP files and documents in the parent folder are historical copies.

## Run the lesson on Windows

Double-click **Start_Senku.cmd**. The first start creates a local Python environment when needed. Keep the console open and use the address printed there. The preferred port is 8765. If another process holds it, Senku picks a free port. Press Ctrl+C to stop.

Python 3.11 or newer with the standard library is sufficient. No external packages, provider keys or cloud accounts are required. In VS Code the optional Python debugger launches the same lesson with F5. Get the project running from PowerShell with these commands.

```powershell
.\Setup.cmd
.\.venv\Scripts\python.exe server.py --open
```

Enable Sound for optional narration. Run the detector and select a fraction slot, then tap groups to add or remove them. Try placing detected frauds and false alerts on the bottom, then false alerts alone on top. Confirm and double false alarms. Compare that with detected frauds on top, followed by a 99% estimate at calculation time.

Committed work survives a refresh in the same browser session. Unsaved selections reset. Closing the server discards learning history. Keep this development service local.

## Verify changes

**Test_Senku.cmd** runs Python tests, the optional Node check when available and a real-browser smoke test. You can run each independently from the project root.

| Command after setup | Checks |
|---|---|
| `.\.venv\Scripts\python.exe -m unittest discover -v` | Exact lesson decisions, request validation, retries, cookies and a live HTTP journey on an ephemeral loopback port |
| `.\.venv\Scripts\python.exe client_check.py` | JavaScript controls and events with server-generated responses, using Node 20+ and a small simulated DOM |
| `.\.venv\Scripts\python.exe browser_check.py` | Chrome or Edge exercises the live server in temporary profiles at two requested window sizes. An optional executable path selects a specific browser |

Check real device audio separately. The browser test uses an isolated test server. Its test routes are absent from normal lesson runs.

## Repository map

- [Current implementation and next work](docs/STATUS.md)
- [Product and engineering specification](docs/Senku_Specification_v4.md)
- [Acceptance scenarios](docs/Senku_Acceptance_v4.md)
- [Earlier design rationale](docs/Senku_Blueprint_v3.md)
- [Lesson state and exact grading](lesson.py)
- [Development server](server.py)
- [Interface](web/index.html) · [Behaviour](web/app.js) · [Styles](web/style.css)

Use the specification for intended behaviour. Check STATUS for what actually ships. Review `git status` and `git diff` before committing related files together. The annotated working history starts at the lightweight tag `a05-baseline`. Keep learner records, caches, private credentials and environments outside commits.
