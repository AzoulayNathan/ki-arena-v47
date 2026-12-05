@echo off
chcp 65001 >nul
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
 echo KI ARENA necessite Node.js 18 ou plus.
 pause
 exit /b 1
)
rem Port distinct pour eviter d'ouvrir l'ancienne V33 encore en cours sur 4173.
set "PORT=4284"
start "KI ARENA V34" /min cmd /c "node scripts\local-server-v19.mjs"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:4284"
echo KI ARENA V34 : http://127.0.0.1:4284
