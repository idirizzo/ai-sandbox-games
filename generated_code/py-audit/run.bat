@echo off
cd /d "%~dp0"
D:\Projects\ai-sandbox\.venv\Scripts\python.exe audit.py %*
goto :END
:END
pause
