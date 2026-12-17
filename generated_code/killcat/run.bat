@echo off
cd /d "%~dp0"
D:\Projects\ai-sandbox\.venv\Scripts\python.exe app.py
if errorlevel 1 echo Exit code %ERRORLEVEL%
:END
pause
