@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv-v47\Scripts\python.exe" (
 echo Lancez d'abord LANCER_SCRAPER_V47.bat.
 pause
 exit /b 1
)
set /p "APP=Chemin du fichier approvals-v44.json : "
set "APP=%APP:"=%"
if not exist "%APP%" (echo Fichier introuvable&pause&exit /b 1)
".venv-v47\Scripts\python.exe" scripts\scraper-v47.py --apply "%APP%"
pause
