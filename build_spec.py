"""Build specification helper for packaging JARVIS into an executable."""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SPEC_FILE = PROJECT_ROOT / "jarvis.spec"

PYINSTALLER_OPTIONS = {
    "name": "JARVIS",
    "onefile": True,
    "windowed": True,
    "icon": str(PROJECT_ROOT / "assets" / "jarvis_icon.ico"),
    "add_data": [
        (str(PROJECT_ROOT / "assets"), "assets"),
    ],
    "hidden_imports": [
        "pyttsx3.drivers.sapi5",
        "speech_recognition",
        "sounddevice",
        "numpy",
        "requests",
        "psutil",
    ],
}

SPEC_CONTENT = f"""# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ["main.py"],
    pathex=[r"{PROJECT_ROOT}"],
    binaries=[],
    datas=[(r"{PROJECT_ROOT / 'assets'}", "assets")],
    hiddenimports={PYINSTALLER_OPTIONS['hidden_imports']},
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
)
p = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    p,
    a.scripts,
    [],
    exclude_binaries=True,
    name="{PYINSTALLER_OPTIONS['name']}",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon=r"{PYINSTALLER_OPTIONS['icon']}",
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name="{PYINSTALLER_OPTIONS['name']}",
)
"""

with SPEC_FILE.open("w", encoding="utf-8") as file:
    file.write(SPEC_CONTENT)
