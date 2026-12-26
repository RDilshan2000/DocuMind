@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.14 -m venv .venv || py -3.13 -m venv .venv || goto fail
)
if not exist ".venv\ready.txt" (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
  echo installed > .venv\ready.txt
)
.venv\Scripts\python.exe launch.py
pause
exit /b
:fail
echo Setup failed. Check Python and your internet connection.
pause
