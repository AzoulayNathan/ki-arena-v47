@echo off
cd /d "%~dp0"
where node >nul 2>&1
if errorlevel 1 (
 echo Node.js 18 ou superieur est requis.
 pause
 exit /b 1
)
start "KI ARENA V36 - SERVEUR" cmd /k "set PORT=4366&& node scripts/local-server-v19.mjs"
timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:4366/"
exit /b 0
