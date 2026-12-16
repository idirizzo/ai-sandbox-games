@echo off
title Chat POC v2 - Local Log Viewer
setlocal
cd /d "%~dp0"

set "SCRIPT=%~dp0chat_poc.py"
if not exist "%SCRIPT%" (
    echo [ERROR] chat_poc.py not found next to this .bat file.
    goto :END
)

set "PY="
if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY (
    if exist "D:\Projects\ai-sandbox\.venv\Scripts\python.exe" set "PY=D:\Projects\ai-sandbox\.venv\Scripts\python.exe"
)

if not defined PY (
    where python >nul 2>nul
    if errorlevel 1 (
        echo [ERROR] Python interpreter not found. Expected venv: D:\Projects\ai-sandbox\.venv
        goto :END
    )
    set "PY=python"
)

echo [INFO] Interpreter : %PY%
echo [INFO] Script      : %SCRIPT%
echo [INFO] URL         : http://127.0.0.1:8000
%PY% "%SCRIPT%"
goto :END

:END
echo.
pause
endlocal
