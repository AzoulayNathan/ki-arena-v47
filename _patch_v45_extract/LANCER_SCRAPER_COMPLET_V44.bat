@echo off
setlocal
cd /d "%~dp0"
if not exist data\REPORTS_V43\catalog-input.json (
 echo Extraire le patch dans la racine du jeu V43.
 pause
 exit /b 1
)
if not exist ".venv-art\Scripts\python.exe" (
 where py >nul 2>nul
 if errorlevel 1 (python -m venv .venv-art) else (py -3 -m venv .venv-art)
 if errorlevel 1 goto FAIL
)
".venv-art\Scripts\python.exe" -m pip install --disable-pip-version-check pillow requests
if errorlevel 1 goto FAIL
echo Recherche pour les six univers. Les interruptions sont reprises via le cache.
".venv-art\Scripts\python.exe" scripts\sources-art-v44.py --discover --search-fallback --stage
set "RESULT=%ERRORLEVEL%"
if exist data\REPORTS_V44\REVIEW_IMAGES.html start "" data\REPORTS_V44\REVIEW_IMAGES.html
if not "%RESULT%"=="0" echo Collecte incomplete - lire data\REPORTS_V44\discovery-errors.json
echo Consultez coverage.csv pour les manques. Ne validez que les identites et droits controles.
pause
exit /b %RESULT%
:FAIL
echo Installation ou lancement en echec. Verifier Python 3 et Internet.
pause
exit /b 1
