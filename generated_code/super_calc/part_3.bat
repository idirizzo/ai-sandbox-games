set "PY="
if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY if exist "%~dp0..\.venv\Scripts\python.exe" set "PY=%~dp0..\.venv\Scripts\python.exe"
if not defined PY for /f "delims=" %%i in ('where python.exe 2^>nul') do set "PY=%%i"

if not defined PY (
   echo error...
   goto :END
)
