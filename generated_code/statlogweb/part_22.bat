@echo off
setlocal EnableDelayedExpansion
title logstatsweb - local log dashboard
cd /d "%~dp0"

set "APP=app.py"
set "PY="

rem --- 1) venv next to this script
if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
rem --- 2) venv one level up
if not defined PY if exist "%~dp0..\..\.venv\Scripts\python.exe" ...
