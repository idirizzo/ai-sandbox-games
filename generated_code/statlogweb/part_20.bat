@echo off
setlocal EnableDelayedExpansion
title logstatsweb - local log dashboard
cd /d "%~dp0"

set "PROJECT_DIR=%~dp0"
set "VENV_PY=%PROJECT_DIR%.venv\Scripts\python.exe"
...
