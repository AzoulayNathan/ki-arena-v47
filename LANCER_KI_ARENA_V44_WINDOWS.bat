@echo off
setlocal
cd /d "%~dp0"
set "PORT=4444"
where node >nul 2>nul
if not errorlevel 1 goto NODE
where py >nul 2>nul
if not errorlevel 1 goto PY
where python >nul 2>nul
if not errorlevel 1 goto PYTHON
echo Installer Node.js 18+ ou Python 3, puis relancer ce fichier.
echo Guide : README_V44.md
pause
exit /b 1
:NODE
call :BROWSER
node scripts\local-server-v19.mjs
goto END
:PY
call :BROWSER
py -3 -m http.server 4444 --bind 127.0.0.1
goto END
:PYTHON
call :BROWSER
python -m http.server 4444 --bind 127.0.0.1
goto END
:BROWSER
start "" /b powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 1; Start-Process 'http://127.0.0.1:4444'"
exit /b
:END
if errorlevel 1 pause
endlocal
