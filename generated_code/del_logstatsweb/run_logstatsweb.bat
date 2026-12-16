@echo off
setlocal
title LogStatsWeb - Chat Logs Stats Server

rem ============================================================
rem  LogStatsWeb POC launcher (ASCII only)
rem  Root logs : D:\Projects\ai-sandbox\chat_logs
rem  URL       : http://127.0.0.1:8000/
rem ============================================================

set "APP_DIR=%~dp0"
set "APP_DIR=%APP_DIR:~0,-1%"
set "SCRIPT=%APP_DIR%\logstatsweb.py"

rem --- ищем venv рядом с проектом или в родителе -----------------
set "PY=%APP_DIR%\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=D:\Projects\ai-sandbox\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=py"

echo.
echo ============================================================
echo  LogStatsWeb POC
echo ============================================================
echo  Project dir : %APP_DIR%
echo  Script      : %SCRIPT%
echo  Python      : %PY%
echo  URL         : http://127.0.0.1:8000/
echo ============================================================
echo.

if not exist "%SCRIPT%" (
    echo [ERROR] logstatsweb.py not found in: %APP_DIR%
    goto END
)

echo [INFO] Starting server...
"%PY%" "%SCRIPT%" --host 127.0.0.1 --port 8000
goto END

:END
echo.
pause
