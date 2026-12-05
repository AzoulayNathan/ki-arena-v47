@echo off
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 (
  echo Node.js 18 ou superieur est requis.
  echo Installer Node.js depuis https://nodejs.org puis relancer.
  pause
  exit /b 1
)
start "KI ARENA V35 SERVER" cmd /k "set PORT=4355&& node scripts/local-server-v19.mjs"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:4355/expedition/index.html"
exit /b 0
