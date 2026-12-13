# Senku Probability Lab

This folder is the working repository for the local probability tutor. Open this folder in VS Code. Work on the files here and use Git history for previous versions. The ZIP files and documents in the parent folder are historical copies.

## Public preview

The GitHub-connected FastAPI deployment uses app.py at the repository root. It serves the lesson at / and /lesson, with the health check at /api/v1/health. The public app serves only the named web files and API routes. It has no access to the local learner database.

The hosted version keeps a browser-local record of up to 500 moves. Each turn sends that record to the server to reconstruct guided practice. Questions are processed for the current reply. The saved record only keeps their effect on hints. Reset progress clears this browser's record. Do not enter personal information. This demo has no accounts, cross-device syncing or secure grading. Use browser_hosted.py for the local preview regression tests.

## Run the lesson on Windows

On a new installation, double-click **Install_Senku.cmd** once. It installs the tested dependencies into .venv, runs the live tests, saves Senku-check.log and opens the lesson on success. For everyday use double-click **Start_Senku.cmd**. Keep the console open and use the address printed there. The preferred port is 8765. If another process holds it, Senku picks a free port. Press Ctrl+C to stop. Restart after source changes, since the API loads its assets at startup.

Use Python 3.11 or newer. The tested environment is Windows with Python 3.13, FastAPI, Pydantic, Uvicorn and Playwright using installed Chrome. No provider key is required. In VS Code the Python debugger launches the lesson with F5. For a fresh PowerShell setup use these commands.

```powershell
.\Setup.cmd
.\.venv\Scripts\python.exe -m pip install -c constraints-windows.txt -r requirements.txt -r requirements-browser.txt
.\.venv\Scripts\python.exe launch.py --open
```

Start with **Dice**. Keep the rolls that total eight, mark the ones with two even dice and enter the fraction. Reverse the question to see which rolls stay in the denominator. Try **Cards** for hearts and face cards, then **Two bags** to vary how often each bag is chosen. Switching examples preserves submitted work within the current session. Enable Sound for optional narration.

### My progress

Open **My progress** above the board. Senku tracks four steps across Dice, Cards and Two bags. The latest observation shows whether you used the clue, found the overlap, formed a fraction or compared two ticket mixes. A round counts one exercise with a submitted answer for that step. Retrying it does not add rounds. A worked example alone adds no round. These are observations during guided practice. They cannot establish mastery or long-term retention.

Choose **Start practice** to work on the suggested skill or **Continue lesson** to return to a saved step. Senku prioritises unresolved attempts, worked examples and steps that needed another try or a cue. A calculation exercise can start with both groups already prepared. For example, after a wrong dice fraction, counting five survivors correctly leads to practice writing the fraction. Counting 36 leads to a reminder about which outcomes belong on the bottom.

### Saved work and privacy

The normal Windows launcher saves automatically in %LOCALAPPDATA%\Senku\probability.sqlite3. Both servers use that same file. Restart using the same browser profile and local address. A long-lived browser cookie identifies your saved lesson across port changes. Clearing cookies or using another profile starts a separate history and can leave the old records on disk. Unsaved edits disappear on reload.

The database contains submitted mathematical work, structured help and check records, response receipts and the current board. Senku does not store audio or typed questions. The database is local and unencrypted. Anyone using this browser profile can access your progress. Use **My progress** in a main example and confirm **Reset progress** to delete the current profile, including the optional application. Other profiles and any external backups remain separate.

### Quick checks

Try keeping just the rolls (2,6), (3,5) and (4,4). Senku takes a few tiles from the board and asks which still fit. Answer on the small tiles, then choose **Edit on the board**. The dashed outlines point to outcomes worth revisiting. Your original selection stays in place until you change it. **Go back and edit** skips the check, and **Show me how** gives the worked solution.

When the groups are right and the fraction is off, Senku checks the counts separately. It keeps your original expression available for editing. After solving the starting **Two bags** problem, try predicting what happens if each bag gets five tickets before changing the ticket mix. Quick checks and predictions are separate from the original answers.

### Ask Senku

Select a few rolls, then choose **Ask Senku**. Tap a tile to inspect it without changing your selection. Try asking “Why does order matter?” and follow up with “What about doubles?” The orange outlines refer to the explanation. Green marks still show your work. Choose **Resume** or press Escape to continue, even halfway through typing a fraction.

Dice, Cards and Two bags use local explanations for common questions. You can ask about the clue, the numerator or denominator, reversing the question, and facts about the current board. A mathematical cue counts as help during the exercise. Questions never count as attempts. The server keeps a local record of the kind of help given, the referenced tile and a request digest. It does not save the question text.

Where supported, **Dictate** starts browser speech recognition. The browser may send audio to its speech service. Check or edit the transcript and press **Ask**. Typing works without microphone permission. **Sound** controls spoken replies separately.

### Optional application

For the optional detector, choose **Application**. Run the detector and select a fraction slot, then tap groups to add or remove them. Try placing detected frauds and false alerts on the bottom, then false alerts alone on top. Confirm and double false alarms. Compare that with detected frauds on top, followed by a 99% estimate at calculation time.

From review choose **Change the fraud rate**. Predict how a 10% fraud rate affects alerts, then compare four populations using the same detector. Bars show the proportions within each alert pool. Counts are displayed beside each comparison.

Choose **Tune the detector** or use **Jump to the 75% challenge** from review. Adjust the false alerts and press **Test my limit**. The dial is a local preview until submitted. Reconstruct the total from equal shares, then use the original frame counts in a camera alert problem. Four practice cases rotate before repeating. This is guided practice.

The application resumes after a restart. Its results are separate from the four main progress skills. Keep this development service local.

To diagnose startup, open /api/v1/health on the printed address. The FastAPI response identifies the transport and SQLite store. If the dependencies are absent, the launcher uses the standard-library service. Use launch.py --offline --open to select that fallback explicitly.

## Verify changes

**Test_Senku.cmd** runs Python tests, the optional Node check when available and a real-browser smoke test. You can run each independently from the project root.

| Command after setup | Checks |
|---|---|
| `.\.venv\Scripts\python.exe -m unittest discover -v` | Exact lesson decisions, request validation, retries, cookies and a live HTTP journey on an ephemeral loopback port |
| `.\.venv\Scripts\python.exe client_check.py` | JavaScript controls and events with server-generated responses, using Node 20+ and a small simulated DOM |
| `.\.venv\Scripts\python.exe browser_check.py` | Playwright uses Chrome, Edge or installed Chromium to exercise the live lesson with keyboard and touch at 1280×900 and 360×820. An optional executable path selects a specific browser |

Check real device audio separately. The Playwright checks use the same routes as the launcher with temporary browser contexts and isolated test data. Without Playwright, browser_check.py runs the older standard-library smoke test only.

## Repository map

- [Current implementation and next work](docs/STATUS.md)
- [Product and engineering specification](docs/Senku_Specification_v4.md)
- [Acceptance scenarios](docs/Senku_Acceptance_v4.md)
- [Earlier design rationale](docs/Senku_Blueprint_v3.md)
- [Lesson state and exact grading](lesson.py)
- [FastAPI service](api.py) · [Launcher](launch.py) · [Offline fallback](server.py)
- [Interface](web/index.html) · [Behaviour](web/app.js) · [Styles](web/style.css)

Use the specification for intended behaviour. Check STATUS for what actually ships. Review `git status` and `git diff` before committing related files together. The annotated working history starts at the lightweight tag `a05-baseline`. Keep learner records, caches, private credentials and environments outside commits.
