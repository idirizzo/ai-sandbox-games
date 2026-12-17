@echo off
setlocal EnableDelayedExpansion

title logstatsweb - local log dashboard
cd /d "%~dp0"

set "APP=app.py"
set "PY="
set "PARENT=%~dp0.."
set "GRAND=%~dp0..\.."

rem --- 1) venv next to script
if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY if exist "%PARENT%\.venv\Scripts\python.exe" set "PY=%PARENT%\.venv\Scripts\python.exe"
if not defined PY if exist "%GRAND%\.venv\Scripts\python.exe" set "PY=%GRAND%\.venv\Scripts\python.exe"
rem --- 2) known absolute venv location
if not defined PY if exist "D:\Projects\ai-sandbox\.venv\Scripts\python.exe" set "PY=D:\Projects\ai-sandbox\.venv\Scripts\python.exe"

if not defined PY (
    echo [logstatsweb] No python found in known locations, trying PATH...
    where python >nul 2>nul
    if errorlevel 1 (
        echo [logstatsweb] ERROR: python.exe not found.
        echo [logstatsweb] Put app.py next to a venv or add python to PATH.
        goto :END
    )
    set "PY=python"
)

echo [logstatsweb] interpreter: !PY!
if not exist "%APP%" (
    echo [logstatsweb] ERROR: %APP% not found in %~dp0
    goto :END
)

rem --- roots diagnostics before server start
"%PY%" "%APP%" --print-roots

echo

⚠️ Ответ достиг лимита 16384 токенов — напиши «продолжи», чтобы получить остаток.
