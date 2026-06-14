# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ["main.py"],
    pathex=[r"C:\Users\DELTA\Documents\jarvis"],
    binaries=[],
    datas=[(r"C:\Users\DELTA\Documents\jarvis\assets", "assets")],
    hiddenimports=['pyttsx3.drivers.sapi5', 'speech_recognition', 'sounddevice', 'numpy', 'requests', 'psutil'],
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
    name="JARVIS",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon=r"C:\Users\DELTA\Documents\jarvis\assets\jarvis_icon.ico",
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name="JARVIS",
)
