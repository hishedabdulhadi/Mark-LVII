@echo off
setlocal
cd /d "%~dp0"
title JARVIS - First Time Setup

echo.
echo  ======================================
echo       JARVIS - Windows Setup
echo  ======================================
echo.
echo This installs the lightweight desktop, microphone and Gemini profile.
echo It does not install optional browser, phone-dashboard or document extras.
echo.

where py >nul 2>&1
if errorlevel 1 (
  echo ERROR: Python Launcher was not found.
  echo Install 64-bit Python 3.11, 3.12 or 3.13, then run this file again.
  echo https://www.python.org/downloads/windows/
  pause
  exit /b 1
)

if exist ".venv\Scripts\python.exe" (
  echo Existing .venv found. Reusing it.
) else (
  py -3.11 -m venv .venv
  if errorlevel 1 py -3.12 -m venv .venv
  if errorlevel 1 py -3.13 -m venv .venv
  if errorlevel 1 (
    echo ERROR: Could not create a virtual environment.
    echo Make sure Python 3.11, 3.12 or 3.13 is installed.
    pause
    exit /b 1
  )
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
  echo ERROR: Could not activate the local environment.
  pause
  exit /b 1
)

python -m pip install --upgrade pip
if errorlevel 1 (
  echo ERROR: pip upgrade failed. Check your internet connection.
  pause
  exit /b 1
)

python setup.py --profile lightweight
if errorlevel 1 (
  echo ERROR: Dependency installation failed.
  echo Check the error above, available disk space and internet connection.
  pause
  exit /b 1
)

echo.
echo Running JARVIS preflight diagnostics...
python scripts\jarvis_diagnostics.py
echo.
echo Setup finished. Use Start-JARVIS.bat to launch JARVIS.
echo Your Gemini key is entered inside the app - never paste it into chat.
pause
