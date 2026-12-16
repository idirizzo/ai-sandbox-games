@echo off
setlocal
title logstatsweb - launcher
cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

where ...
