@echo off
cd /d "%~dp0"
call npm test
if errorlevel 1 (pause&exit /b 1)
echo Tests moteur OK. Pour QA navigateur, installez Python playwright et lancez scripts\qa-v47.py.
pause
