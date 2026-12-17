@echo off
cd /d "%~dp0"
set PY=D:\Projects\ai-sandbox\.venv\Scripts\python.exe
if not exist "%PY%" set PY=python
"%PY%" app.py
goto :END

:END
pause
