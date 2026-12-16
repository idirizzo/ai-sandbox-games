@echo off
setlocal
title Calculator - Web UI
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Virtual environment not found: .venv
  goto :END
)

start "" /min cmd /c "http://127.0.0.1:8034"
.venv\Scripts\python.exe app.py

:END

⚠️ Ответ достиг лимита 16384 токенов — напиши «продолжи», чтобы получить остаток.
