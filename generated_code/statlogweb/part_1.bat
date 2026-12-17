@echo off
setlocal EnableDelayedExpansion

title logstatsweb - local log dashboard
cd /d "%~dp0"

rem ================== settings ==================
set "APP=app.py"
set "PY="
set "PARENT=%~dp0.."
set "GRAND=%~dp0..\.."
set "KNOWN_HOME=D:\Projects\ai-sandbox\.venv\Scripts\python.exe"

if not defined LOGSTATS_HOST set "LOGSTATS_HOST=127.0.0.1"
if not defined LOGSTATS_PORT set "LOGSTATS_PORT=8765"

rem ================== 1) interpreter search ==================
echo [logstatsweb] searching python interpreter...

if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY if exist "%PARENT%\.venv\Scripts\python.exe" set "PY=%PARENT%\.venv\Scripts\python.exe"
if not defined PY if exist "%GRAND%\.venv\Scripts\python.exe" set "PY=%GRAND%\.venv\Scripts\python.exe"
if not defined PY if exist "%KNOWN_HOME%" set "PY=%KNOWN_HOME%"

if not defined PY (
    echo [logstatsweb] no venv found, falling back to PATH...
    where python >nul 2>nul
    if errorlevel 1 (
        echo [logstatsweb] ERROR: python.exe was not found.
        echo [logstatsweb] Expected one of: .venv\Scripts\python.exe next to this script,
        echo [logstatsweb] a venv in parent folders, or python added to PATH.
        goto :END
    )
    set "PY=python"
)

echo [logstatsweb] interpreter: !PY!

if not exist "%APP%" (
    echo [logstatsweb] ERROR: %APP% not found next to this script.
    goto :END
)

rem ================== 2) roots diagnostics ==================
echo.
echo [logstatsweb] resolving log roots...
"%PY%" "%APP%" --print-roots
echo.

rem ================== 3) server start ==================
echo [logstatsweb] starting dashboard on http://%LOGSTATS_HOST%:%LOGSTATS_PORT%/
echo [logstatsweb] press Ctrl+C to stop, then this window closes at :END
echo.

"%PY%" "%APP%" --host %LOGSTATS_HOST% --port %LOGSTATS_PORT%

goto :END

:END
echo.
echo [logstatsweb] done.
pause
endlocal
