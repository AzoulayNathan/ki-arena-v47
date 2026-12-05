@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js 18 ou plus recent est necessaire. https://nodejs.org/
  pause
  exit /b 1
)
set "PORT=4399"
echo.
echo KI ARENA V39 - http://127.0.0.1:4399
start "" "http://127.0.0.1:4399"
node scripts\local-server-v19.mjs
if errorlevel 1 pause
endlocal
