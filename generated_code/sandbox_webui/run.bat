@echo off
setlocal EnableDelayedExpansion
title Sandbox WebUI Launcher

set "ROOT=%~dp0"
set "SANDBOX_ROOT=D:\Projects\ai-sandbox"

rem ---------- candidate list (priority order) ----------
set "C1=%ROOT%.venv\Scripts\python.exe"
set "C2=%ROOT%venv\Scripts\python.exe"
set "C3=%SANDBOX_ROOT%\.venv\Scripts\python.exe"
set "C4=%SANDBOX_ROOT%\venv\Scripts\python.exe"

echo [INFO] Root folder : %ROOT%
echo.
echo [INFO] Candidates checked:
if defined PYTHON_VENV (
    echo   0. PYTHON_VENV = %PYTHON_VENV%
) else (
    echo   0. PYTHON_VENV = ^(not set^)
)
echo   1. %C1%
echo   2. %C2%
echo   3. %C3%
echo   4. %C4%
echo.

rem ---------- resolve python.exe ----------
set "PY="
if defined PYTHON_VENV if exist "%PYTHON_VENV%" set "PY=%PYTHON_VENV%"
if not defined PY if exist "%C1%" set "PY=%C1%"
if not defined PY if exist "%C2%" set "PY=%C2%"
if not defined PY if exist "%C3%" set "PY=%C3%"
if not defined PY if exist "%C4%" set "PY=%C4%"

rem ---------- auto-create venv when nothing found ----------
if not defined PY (
    echo [WARN] No virtual environment found. Creating one ...
    where py >nul 2>nul
    if not errorlevel 1 (
        echo [INFO] Using py launcher: py -3 -m venv "%ROOT%.venv"
        py -3 -m venv "%ROOT%.venv"
    ) else (
        echo [INFO] Using python from PATH: python -m venv "%ROOT%.venv"
        python -m venv "%ROOT%.venv"
    )
    if exist "%C1%" set "PY=%C1%"
)

rem ---------- final validation and launch ----------
echo.
if not defined PY (
    echo [ERROR] Virtual environment still not found after auto-create.
    echo         Run check_env.bat for diagnostics.
    goto :END
)

echo [INFO] Python      : %PY%
"%PY%" --version >nul 2>nul
if errorlevel 1 (
    echo [ERROR] "%PY%" is not executable ^(broken venv or missing base interpreter^).
    goto :END
)

echo [INFO] Starting Sandbox WebUI server ...
"%PY%" "%ROOT%server.py"

if errorlevel 1 (
    echo [ERROR] Server stopped with an error. Check logs\server.log
) else (
    echo [INFO] Server stopped normally.
)
goto :END

:END
echo.
pause
