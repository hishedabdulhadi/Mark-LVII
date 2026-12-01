@echo off
setlocal
cd /d "%~dp0"
title JARVIS

if not exist ".venv\Scripts\python.exe" (
  echo JARVIS has not been installed in this folder yet.
  echo Run setup_jarvis_windows.bat first.
  pause
  exit /b 1
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
  echo ERROR: Could not activate the JARVIS environment.
  pause
  exit /b 1
)

python main.py
if errorlevel 1 (
  echo.
  echo JARVIS exited with an error. Run scripts\jarvis_diagnostics.py
  echo and review the console output above.
  pause
)
