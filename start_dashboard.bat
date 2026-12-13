@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
  start "Finance Tracker Dashboard Server" cmd /k "py -3 scripts\start_dashboard.py"
  exit /b 0
)
where python >nul 2>&1
if not errorlevel 1 (
  start "Finance Tracker Dashboard Server" cmd /k "python scripts\start_dashboard.py"
  exit /b 0
)
echo ERROR: Python was not found.
echo Install Python 3 from https://www.python.org/downloads/windows/
echo During installation enable "Add Python to PATH".
pause
exit /b 1
