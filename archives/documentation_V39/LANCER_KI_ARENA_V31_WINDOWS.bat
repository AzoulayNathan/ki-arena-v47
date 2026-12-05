@echo off
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js 18+ requis. & pause & exit /b 1)
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:4173"
node scripts/local-server-v19.mjs
