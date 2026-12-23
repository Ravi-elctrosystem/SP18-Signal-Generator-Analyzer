@echo off
setlocal DisableDelayedExpansion
title SP18 - Local Signal Lab
pushd "%~dp0" || goto failed
if not exist "launch.py" goto missing
if not exist "app.py" goto missing
if not exist "requirements.txt" goto missing
if exist ".venv\Scripts\python.exe" goto run
echo [1/4] Creating an isolated Python 3.12 environment...
py -3.12 -V >nul 2>&1
if errorlevel 1 goto fallback
py -3.12 -m venv .venv
if errorlevel 1 goto failed
goto run
:fallback
python -c "import sys;sys.exit(sys.version_info[:2] != (3,12))" >nul 2>&1
if errorlevel 1 goto nopy
python -m venv .venv
if errorlevel 1 goto failed
:run
".venv\Scripts\python.exe" -u launch.py
if errorlevel 1 goto failed
popd
exit /b 0
:missing
echo Extract ALL of the ZIP into a new folder. Keep START_SP18.bat beside app.py and launch.py.
goto failed
:nopy
echo Python 3.12 was not found. Install 64-bit Python 3.12 with the Python launcher.
echo Check installed versions with py -0p and retry.
:failed
echo SP18 stopped. Review the message above. No administrator rights are needed.
pause
exit /b 1
