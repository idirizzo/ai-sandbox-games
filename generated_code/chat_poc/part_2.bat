@echo off
setlocal
title chat_poc - HALDI log report parser

rem --- resolve project root from .bat location ---------------------
set "ROOT=%~dp0"
set "ROOT=%ROOT:~0,-1%"

rem --- pick python interpreter --------------------------------------
set "PY=%ROOT%\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

rem --- run parser ----------------------------------------------------
"%PY%" "%ROOT%\chat_poc.py" --src "D:\Projects\ai-sandbox\chat_logs" --out "%ROOT%\chat_poc_report.html" --open

set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" (
    echo.
    echo [chat_poc] exit code: %RC%
)

echo.
echo [chat_poc] done, report: chat_poc_report.html
goto :END

:END
pause
