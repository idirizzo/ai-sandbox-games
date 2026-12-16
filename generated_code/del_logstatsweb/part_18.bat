@echo off
setlocal enabledelayedexpansion
title logstatsweb launcher
cd /d "%~dp0"

set "VENV_PY=%~dp0.venv\Scripts\python.exe"
if not exist "%VENV_PY%" (
  echo [!] Virtual environment not found: .venv\Scripts\python.exe
  echo     Expected location: %~dp0.venv
  goto :END
)

echo [*] Starting logstatsweb dashboard ...
"%VENV_PY%" "%~dp0app.py"
goto :END

:END
echo.
pause
