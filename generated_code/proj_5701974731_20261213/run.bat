@echo off
cd /d "%~dp0"
D:\Projects\ai-sandbox\.venv\Scripts\python.exe app.py
if errorlevel 1 (
    echo.
    echo Запуск не удался. Проверь путь к Python и файл app.py.
)
:END
pause
