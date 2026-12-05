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
%PYEXE% -m pip install --disable-pip-version-check -q pillow requests numpy
if errorlevel 1 (
  echo Echec installation dependances Python.
  pause
  exit /b 1
)
%PYEXE% scripts\sources-art-v44.py --plan
if errorlevel 1 goto END
%PYEXE% scripts\sources-art-v44.py --discover --search-fallback
if errorlevel 1 goto END
%PYEXE% scripts\sources-art-v44.py --auto-strong --status
%PYEXE% scripts\design-original-art-v44.py
%PYEXE% scripts\build-review-dashboard-v44.py
start "" data\REPORTS_V44\REVIEW_IMAGES.html
echo Scraping termine. Valider dans REVIEW_IMAGES.html puis APPLIQUER_IMAGES_VALIDEES_V44_WINDOWS.bat
:END
pause
endlocal
