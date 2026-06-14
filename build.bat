@echo off
REM Build script for creating the JARVIS Windows executable
setlocal enabledelayedexpansion
set SCRIPT_DIR=%~dp0
set PYTHON_EXE=%SCRIPT_DIR%.venv\Scripts\python.exe

if not exist "%PYTHON_EXE%" (
    echo Virtual environment Python not found at "%PYTHON_EXE%".
    echo Activate your workspace environment or install dependencies in ".venv".
    exit /b 1
)

REM Regenerate the JARVIS icon with the latest design.
"%PYTHON_EXE%" "%SCRIPT_DIR%generate_icon.py"
if %ERRORLEVEL% NEQ 0 (
    echo Failed to generate icon.
    exit /b %ERRORLEVEL%
)

REM Ensure building from the current source state.
"%PYTHON_EXE%" -m py_compile "%SCRIPT_DIR%main.py"
if %ERRORLEVEL% NEQ 0 (
    echo Python syntax check failed. Fix errors before building.
    exit /b %ERRORLEVEL%
)

REM Remove any previous build artifacts to avoid stale executables.
if exist "%SCRIPT_DIR%dist\JARVIS.exe" del /f /q "%SCRIPT_DIR%dist\JARVIS.exe"
if exist "%SCRIPT_DIR%dist" rmdir /s /q "%SCRIPT_DIR%dist"
if exist "%SCRIPT_DIR%build" rmdir /s /q "%SCRIPT_DIR%build"
if exist "%SCRIPT_DIR%JARVIS.spec" del /f /q "%SCRIPT_DIR%JARVIS.spec"

REM Remove old desktop shortcut to refresh icon cache
if exist "%USERPROFILE%\Desktop\JARVIS.lnk" del /f /q "%USERPROFILE%\Desktop\JARVIS.lnk"

"%PYTHON_EXE%" "%SCRIPT_DIR%build_spec.py"
if %ERRORLEVEL% NEQ 0 (
    echo Failed to generate JARVIS.spec.
    exit /b %ERRORLEVEL%
)

"%PYTHON_EXE%" -m PyInstaller --noconfirm --clean "%SCRIPT_DIR%JARVIS.spec"

if %ERRORLEVEL% EQU 0 (
    echo Build succeeded.
    "%PYTHON_EXE%" "%SCRIPT_DIR%make_shortcut.py"
    echo Desktop shortcut should now be created on your desktop with the new icon.
) else (
    echo Build failed. Close any running JARVIS.exe or dist\JARVIS.exe and try again.
)
