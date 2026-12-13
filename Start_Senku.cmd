@echo off
cd /d "%~dp0"
call Setup.cmd
if errorlevel 1 (
    pause
    exit /b 1
)
".venv\Scripts\python.exe" server.py --open
if errorlevel 1 pause
