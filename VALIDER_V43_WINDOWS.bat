@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js 18+ est requis pour la validation.
  pause
  exit /b 1
)
call npm test
if errorlevel 1 (
  echo Tests en echec.
  pause
  exit /b 1
)
node scripts\ui-report-v43.mjs
if errorlevel 1 (
  echo Echec generation rapport UI.
  pause
  exit /b 1
)
echo Rapport genere : data\REPORTS_V43\UI_REPORT_V43.md
start "" data\REPORTS_V43\UI_REPORT_V43.md
start "" http://127.0.0.1:4400
set PORT=4400
node scripts\local-server-v19.mjs
endlocal
