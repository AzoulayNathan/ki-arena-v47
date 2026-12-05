@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
 echo Node.js 18+ requis.
 pause
 exit /b 1
)
call npm test
if errorlevel 1 goto FAIL
if exist ".venv-art\Scripts\python.exe" (
 ".venv-art\Scripts\python.exe" tests\test_art_v44.py
 if errorlevel 1 goto FAIL
 ".venv-art\Scripts\python.exe" scripts\sources-art-v44.py --plan
 if errorlevel 1 goto FAIL
) else (
 echo Pour tester le pipeline Python, lancer d'abord LANCER_SCRAPER_COMPLET_V44.bat.
)
echo Tests termines.
pause
exit /b 0
:FAIL
echo Un test a echoue.
pause
exit /b 1
