@echo off
cd /d "%~dp0"
if not exist "powerbi\PBIP\Personal_Expense_Tracker.pbip" (
  echo Power BI project not found. Clone the full repository.
  pause
  exit /b 1
)
start "" "powerbi\PBIP\Personal_Expense_Tracker.pbip"
echo Opening native Power BI project. See powerbi\OPEN_NATIVE_PROJECT.md for refresh and Save As instructions.
pause
