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
set /p APPROVALS=Chemin du fichier approvals-v44.json : 
if "%APPROVALS%"=="" (
  echo Chemin vide.
  pause
  exit /b 1
)
%PYEXE% -m pip install --disable-pip-version-check -q pillow requests
%PYEXE% scripts\sources-art-v44.py --apply "%APPROVALS%" --status
pause
endlocal
