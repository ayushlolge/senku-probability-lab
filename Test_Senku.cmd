@echo off
cd /d "%~dp0"
call Setup.cmd
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m unittest discover -v
if errorlevel 1 goto failed
echo Python and live HTTP checks passed.
where.exe node >nul 2>nul
if errorlevel 1 (
    echo Node is unavailable. Skipping optional client replay.
) else (
    ".venv\Scripts\python.exe" client_check.py
    if errorlevel 1 goto failed
)
echo Running browser checks...
".venv\Scripts\python.exe" browser_check.py
if errorlevel 1 goto failed
echo All checks passed.
pause
exit /b 0
:failed
echo See the failed step above.
pause
exit /b 1
