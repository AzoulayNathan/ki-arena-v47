@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
if not exist ".venv-v47\Scripts\python.exe" %PYTHON% -m venv .venv-v47
if errorlevel 1 goto FAIL
".venv-v47\Scripts\python.exe" -m pip install --disable-pip-version-check pillow requests
if errorlevel 1 goto FAIL
".venv-v47\Scripts\python.exe" scripts\scraper-v47.py --run --all-cards
if errorlevel 1 goto FAIL
start "" "data\REPORTS_V44\REVIEW_IMAGES.html"
echo Revue : verifiez identite, forme et droits, puis exportez approvals-v44.json.
pause
exit /b 0
:FAIL
echo Echec. Consultez les rapports, verifiez Internet et relancez.
pause
exit /b 1
