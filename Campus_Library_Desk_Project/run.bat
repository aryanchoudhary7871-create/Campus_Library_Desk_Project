@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto missing_venv
if not exist "instance\library.db" goto missing_database
call ".venv\Scripts\activate.bat"
start "" http://127.0.0.1:5000
python app.py
if errorlevel 1 echo The library server stopped with an error. Run setup.bat if packages are missing.
pause
exit /b 0

:missing_venv
echo The project environment is missing. Run setup.bat first.
pause
exit /b 1

:missing_database
echo The library database is missing. Run setup.bat first to initialize demo data.
pause
exit /b 1
