rem ---------- roots preview ----------
"%PYFOUND%" "%~dp0app.py" --print-roots --no-browser
if errorlevel 1 echo [logstatsweb] roots check failed, continuing anyway
