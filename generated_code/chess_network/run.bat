@echo off
cd /d "%~dp0"
set HOST=0.0.0.0
set PORT=8081
D:\Projects\ai-sandbox\.venv\Scripts\python.exe app.py
if errorlevel 1 goto :CRASH
goto :END
:CRASH
echo Server stopped with an error - check the output above.
:END
pause
