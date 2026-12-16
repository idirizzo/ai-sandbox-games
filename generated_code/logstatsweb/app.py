@echo off
setlocal
title LogStats Web POC - 127.0.0.1:8000

rem ============================================================
rem  LogStats Web launcher (ASCII only)
rem  Root logs is hardcoded in scanner.py:
rem  D:\Projects\ai-sandbox\chat_logs
rem ============================================================

set "PROJ_DIR=%~dp0"
set "PROJ_DIR=%PROJ_DIR:~0,-1%"
set "VENV_PY=%PROJ_DIR%\.venv\Scripts\python.exe"
set "APP=%PROJ_DIR%\app.py"
set "URL=http://127.0.0.1:8000/"

echo ============================================================
echo  LogStats Web POC
echo  Project : %PROJ_DIR%
echo  URL     : %URL%
echo ============================================================
echo.

if not exist "%APP%" (
    echo [ERROR] app.py not found in %PROJ_DIR%
    goto END
)

if not exist "%VENV_PY%" (
    echo [WARN] venv python not found: %VENV_PY%
    echo [WARN] falling back to system python
    set "PY=python"
) else (
    set "PY=%VENV_PY%"
)

echo Starting server on http://127.0.0.1:8000/ ...
start "" /D "%PROJ_DIR%" cmd /k "title LogStats Web - server & cd /d "%PROJ_DIR%" & %PY% app.py --host 127.0.0.1 --port 8000"

echo Waiting for the server to start...
timeout /t 3 /nobreak >nul

start "" "%URL%"

echo.
echo Server window opened in a separate tab.
echo Close it manually when you are done.
echo.

:END
pause
