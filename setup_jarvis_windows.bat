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

if exist ".venv\Scripts\python.exe" (
  echo Existing .venv found. Reusing it.
  goto :activate
)

where py >nul 2>&1
if not errorlevel 1 (
  echo Python Launcher found. Looking for Python 3.11, 3.12 or 3.13...
  py -3.11 -m venv .venv >nul 2>&1
  if not errorlevel 1 goto :activate
  py -3.12 -m venv .venv >nul 2>&1
  if not errorlevel 1 goto :activate
  py -3.13 -m venv .venv >nul 2>&1
  if not errorlevel 1 goto :activate
)

where python >nul 2>&1
if not errorlevel 1 (
  echo Trying Python from PATH...
  python -c "import sys; raise SystemExit(0 if (3,11) <= sys.version_info[:2] < (3,14) and sys.maxsize > 2**32 else 1)" >nul 2>&1
  if not errorlevel 1 (
    python -m venv .venv
    if not errorlevel 1 goto :activate
  )
)

echo.
echo ERROR: No compatible 64-bit Python 3.11, 3.12 or 3.13 installation was found.
echo.
echo Install Python 3.11, 3.12 or 3.13 from:
echo https://www.python.org/downloads/windows/
echo.
echo IMPORTANT during installation:
echo 1. Tick "Add python.exe to PATH".
echo 2. Keep "Python Launcher" selected if the installer offers it.
echo 3. Finish installation, close this window, and run this file again.
echo.
pause
exit /b 1

:activate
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
