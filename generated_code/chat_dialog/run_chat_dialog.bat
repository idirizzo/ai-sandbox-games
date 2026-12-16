@echo off
title Chat POC v3 - dialog viewer
setlocal
cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=D:\Projects\ai-sandbox\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

echo [INFO] Starting Chat POC v3 ...
echo [INFO] URL: http://127.0.0.1:8000
"%PY%" chat_dialog.py

if errorlevel 1 (
    echo [WARN] Interpreter failed, trying system python...
    python chat_dialog.py
)

:END
echo.
pause
