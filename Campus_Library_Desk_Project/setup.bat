@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if not errorlevel 1 goto use_launcher
where python >nul 2>nul
if errorlevel 1 goto no_python
python --version
if errorlevel 1 goto no_python
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if errorlevel 1 goto failed
goto install

:use_launcher
py -3 --version
if errorlevel 1 goto no_python
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 goto failed

:install
call ".venv\Scripts\activate.bat"
if errorlevel 1 goto failed
python -m pip install -r requirements.txt
if errorlevel 1 goto failed
python scripts\seed_database.py
if errorlevel 1 goto failed
echo.
echo Setup complete. Start the application with run.bat.
pause
exit /b 0

:no_python
echo Python 3 was not found. Install Python 3.10 or newer and enable the Python launcher.
pause
exit /b 1

:failed
echo Setup stopped because a command failed. Read the error above and try again.
pause
exit /b 1
