@echo off
setlocal

cd /d "%~dp0"
title CodeSage AI Launcher

echo Starting CodeSage AI...

if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=python"
)

echo Checking Python dependencies...
"%PYTHON_EXE%" -c "import flask, dotenv" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    "%PYTHON_EXE%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo Launching local server on http://127.0.0.1:5000/
start "" http://127.0.0.1:5000/
"%PYTHON_EXE%" app.py

endlocal
