@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python 3 est requis.
    pause
    exit /b 1
  )
  set "PYEXE=python"
) else (
  set "PYEXE=py -3"
)
%PYEXE% -m pip install --disable-pip-version-check -q pillow requests
if errorlevel 1 (
  echo Echec installation dependances Python.
  pause
  exit /b 1
)
%PYEXE% scripts\sources-art-v43.py --plan
if errorlevel 1 goto END
%PYEXE% scripts\sources-art-v43.py --discover --search-fallback
if errorlevel 1 goto END
start "" data\REPORTS_V43\REVIEW_IMAGES.html
echo Scraping termine. Valider ensuite les images dans REVIEW_IMAGES.html
:END
pause
endlocal
