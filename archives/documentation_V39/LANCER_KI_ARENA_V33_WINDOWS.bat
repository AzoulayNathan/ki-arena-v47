@echo off
chcp 65001 >nul
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
 echo Node.js 18 ou plus est requis.
 echo Installe Node.js puis relance ce fichier.
 pause
 exit /b 1
)
start "KI ARENA SERVER" /min cmd /c "node scripts\local-server-v19.mjs"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:4173"
echo KI ARENA est accessible sur http://127.0.0.1:4173
