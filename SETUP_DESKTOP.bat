@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python setup_desktop.py %*
) else (
  py -3 setup_desktop.py %*
)
if errorlevel 1 (
  echo Setup failed. Install Python 3.12+ and read README.md.
  pause
  exit /b 1
)
pause
