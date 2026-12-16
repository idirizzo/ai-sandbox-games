@echo off
cls
title DIMAlog stats web launcher

cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"

if not exist "%PY%" (
    set "PY=python"
)

echo Starting DIMAlog stats web server...
echo URL: http://127.0.0.1:8010
echo Close this window to stop the server.
echo.

%PY% app.py

if errorlevel 1 (
    echo.
    echo Server exited with an error code %errorlevel%.
    goto END
)

goto END

:END
echo.
echo Press any key to close this window.
pause > nul
