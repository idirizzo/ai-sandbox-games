@echo off
setlocal enableextensions
title Super Calc - http.server 8090
chcp 65001 >nul

cd /d "%~dp0"

set "PORT=8090"
set "URL=http://127.0.0.1:%PORT%/"

rem ---------- locate python.exe ------------------------------------------
set "PY="
if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY if exist "%~dp0..\.venv\Scripts\python.exe" set "PY=%~dp0..\.venv\Scripts\python.exe"
if not defined PY for /f "delims=" %%i in ('where python.exe 2^>nul') do set "PY=%%i"

if not defined PY (
    echo.
    echo   [ERROR] python.exe not found.
    echo   Checked: %~dp0.venv\Scripts\python.exe
    echo            %~dp0..\.venv\Scripts\python.exe
    echo            PATH ^(^where python.exe^)
    echo.
    goto :END
)

echo   Python: %PY%
echo   Folder: %~dp0

rem ---------- open browser -------------------------------------------------
start "" "%URL%"

rem ---------- start server (blocking, same window) ------------------------
echo.
echo   Server: %URL%   Ctrl+C to stop.
echo.
"%PY%" -m http.server %PORT% --directory "%~dp0"

:END
echo.
pause
