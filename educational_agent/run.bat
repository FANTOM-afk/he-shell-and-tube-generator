@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run these commands in this folder:
  echo python -m venv .venv
  echo .venv\Scripts\python.exe -m pip install -r requirements.txt
  pause
  exit /b 1
)
".venv\Scripts\python.exe" server.py
if errorlevel 1 pause
