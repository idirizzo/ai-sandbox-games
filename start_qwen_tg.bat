@echo off
title QwenDeploy
chcp 65001 > nul
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=2
cd /d D:\Projects\ai-sandbox-deploy
:loop
"C:\Users\idiri\AppData\Local\Programs\Python\Python312\python.exe" qwen_tg_bot.py
echo [%date% %time%] QwenDeploy exited with code %errorlevel%, restarting in 3s... >> D:\Projects\ai-sandbox-deploy\logs\crash.log
timeout /t 3 /nobreak > nul
goto loop
