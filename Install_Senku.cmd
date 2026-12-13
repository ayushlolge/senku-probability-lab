@echo off
setlocal
cd /d "%~dp0"
call Setup.cmd
if errorlevel 1 goto failed
set "PY=.venv\Scripts\python.exe"
echo Installing FastAPI and Uvicorn into SenkuLab's virtual environment...
"%PY%" -m pip install --disable-pip-version-check --only-binary=:all: -c constraints-windows.txt -r requirements.txt
if errorlevel 1 goto failed
"%PY%" -c "import fastapi, uvicorn; print('FastAPI', fastapi.__version__, 'Uvicorn', uvicorn.__version__)"
if errorlevel 1 goto failed
echo Installing browser test tools for the Chrome or Edge already on this computer...
"%PY%" -m pip install --disable-pip-version-check --only-binary=:all: -c constraints-windows.txt -r requirements-browser.txt
if errorlevel 1 goto failed
"%PY%" -m pip check
if errorlevel 1 goto failed
"%PY%" -c "from playwright.sync_api import sync_playwright; print('Senku installation complete.')"
if errorlevel 1 goto failed
echo Checking FastAPI and the browser. Results will also be saved in Senku-check.log.
"%PY%" -m unittest discover -v > Senku-check.log 2>&1
if errorlevel 1 goto checkfailed
"%PY%" browser_live.py >> Senku-check.log 2>&1
if errorlevel 1 goto checkfailed
type Senku-check.log
echo Verified. Opening the lesson now.
call Start_Senku.cmd
exit /b 0
:checkfailed
type Senku-check.log
echo Installation finished but a test failed. Keep Senku-check.log for troubleshooting.
pause
exit /b 1
:failed
echo Installation stopped. Check the message above.
pause
exit /b 1
