@echo off
setlocal
title Chat POC Launcher
cd /d "%~dp0"
set "PY=D:\Projects\ai-sandbox\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
%PY% "%~dp0chat_poc.py"
if errorlevel 1 goto :ERROR
goto :END

:ERROR
echo [ERROR] chat_poc.py exited with a non-zero code.

:END
pause
