@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  echo Python is not available on PATH. Install Python and retry.
  pause
  exit /b 1
)
start "Finance Dashboard Server" cmd /k "python -m http.server 8000"
timeout /t 3 /nobreak >nul
start "" "http://localhost:8000/dashboard/index.html"
echo The dashboard server is running in a separate command window.
echo Close that server window to stop serving the project.
exit /b 0
