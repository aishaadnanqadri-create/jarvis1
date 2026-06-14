# JARVIS Windows Desktop Installation Guide

## Prerequisites

- Windows 10
- Python 3.14.5 installed
- Git or access to the project folder at `C:\Users\DELTA\Desktop\jarvis`

## Step 1: Create and activate the virtual environment

Open PowerShell and run:

```powershell
cd C:\Users\DELTA\Desktop\jarvis
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Step 2: Install required packages

```powershell
pip install -r requirements.txt
```

## Step 3: Generate the custom JARVIS icon

```powershell
python generate_icon.py
```

This will create `assets\jarvis_icon.ico`.

## Step 4: Build the Windows executable with PyInstaller

```powershell
pyinstaller --onefile --windowed --icon=assets\jarvis_icon.ico main.py
```

If you prefer an automated build, run:

```powershell
build.bat
```

## Step 5: Locate the executable

After the build completes, the executable will be available in:

```powershell
dist\main.exe
```

Rename `main.exe` to `JARVIS.exe` for clarity.

## Step 6: Create the desktop shortcut

The app will automatically create a desktop shortcut when launched from the executable if it is packaged.

If you want to create the shortcut manually, run JARVIS and open the settings panel. Enable `Start with Windows` if desired.

## Step 7: Install on another Windows PC

1. Copy the `dist\JARVIS.exe` executable onto the target PC.
2. Copy `assets\jarvis_icon.ico` to the same folder if needed.
3. Install Python 3.14.5 and create a virtual environment only if you want to rebuild from source.
4. Double-click `JARVIS.exe` to launch the app.
5. Use the settings panel to add the app to Windows startup.

## Notes

- The app hides the Python console window when launched.
- Launching the executable will display the splash screen then open the main holographic interface.
- If you want JARVIS to start automatically on login, enable `Start with Windows` in Settings.
