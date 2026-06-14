@echo off
REM JARVIS Web Server Launcher for Windows
REM This script starts the JARVIS web interface

echo.
echo ╔════════════════════════════════════════╗
echo ║   JARVIS Web Interface Launcher        ║
echo ╚════════════════════════════════════════╝
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org
    pause
    exit /b 1
)

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
)

REM Start the web server
echo Starting JARVIS Web Server...
echo.
python web_launcher.py %*

pause
