@echo off
title ai-sandbox launcher (cat_tank_v3 : 8080 + chess_8081 : 8081)
cd /d "%~dp0"

start "cat_tank_v3" /d "%~dp0cat_tank_v3" cmd /c run.bat
start "chess_8081"  /d "%~dp0chess_8081"  cmd /c run.bat

:END
pause
