@echo off
setlocal EnableDelayedExpansion
title Sandbox WebUI - Environment Diagnostics

set "ROOT=%~dp0"
set "SANDBOX_ROOT=D:\Projects\ai-sandbox"

echo ================= ENVIRONMENT REPORT =================
echo.
echo [ROOT] %ROOT%
echo [SANDBOX_ROOT] %SANDBOX_ROOT%
echo.

echo ---------- python.exe candidates ----------
call :CHECK "%ROOT%.venv\Scripts\python.exe"
call :CHECK "%ROOT%venv\Scripts\python.exe"
call :CHECK "%SANDBOX_ROOT%\.venv\Scripts\python.exe"
call :CHECK "%SANDBOX_ROOT%\venv\Scripts\python.exe"
if defined PYTHON_VENV call :CHECK "%PYTHON_VENV%"
echo.

echo ---------- system interpreters on PATH ----------
where python >nul 2>nul && (for /f "delims=" %%i in ('where python') do echo   python -^> %%i) || echo   python: not found
where py >nul 2>nul && (for /f "delims=" %%i in ('where py') do echo   py     -^> %%i) || echo   py: not found
echo.

echo ---------- folder listing of project root ----------
dir "%ROOT%" | findstr /i "Directory .venv venv" >nul 2>nul
dir "%ROOT%"
echo.

echo ---------- folder listing of sandbox root ----------
if exist "%SANDBOX_ROOT%" (
    dir "%SANDBOX_ROOT%"
) else (
    echo   %SANDBOX_ROOT% does not exist
)
echo.

echo ========================================================
pause
goto :EOF

:CHECK
rem %1 = absolute path to python.exe candidate
if exist "%~1" (
    echo   [OK] %~1
) else (
    echo   [--] %~1
)
goto :EOF
