@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv-art\Scripts\python.exe" (
 echo Lancer d'abord LANCER_SCRAPER_COMPLET_V44.bat
 pause
 exit /b 1
)
set /p APPROVALS=Chemin du fichier approvals-v44.json : 
set "APPROVALS=%APPROVALS:"=%"
if not exist "%APPROVALS%" (
 echo Fichier introuvable.
 pause
 exit /b 1
)
".venv-art\Scripts\python.exe" scripts\sources-art-v44.py --apply "%APPROVALS%"
set "RESULT=%ERRORLEVEL%"
echo Consulter data\REPORTS_V44\import-report.json puis relancer le jeu.
pause
exit /b %RESULT%
