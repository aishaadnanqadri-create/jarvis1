"""Jarvis configuration file.

This module defines constants, paths, and default settings for the JARVIS assistant.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

APP_NAME = "JARVIS"
VERSION = "1.0.0"
DEFAULT_WAKE_WORD = "jarvis"
DEFAULT_SLEEP_WORD = "sleep"
SLEEP_KEYWORDS = ["sleep", "good night", "go to sleep"]

IS_ANDROID = "ANDROID_ARGUMENT" in os.environ


def get_build_datetime() -> str:
    """Return a human-readable build datetime from the executable or source path."""
    if getattr(sys, "frozen", False):
        path = Path(sys.executable)
    else:
        path = Path(sys.argv[0]).resolve()
        if not path.exists():
            path = Path(__file__).resolve()

    try:
        return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    except OSError:
        return "Unknown"


def get_source_path() -> Path:
    """Return the current source or executable path for this build."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve()

    path = Path(sys.argv[0]).resolve()
    if path.exists():
        return path
    return Path(__file__).resolve().parent


if getattr(sys, "frozen", False):
    APPLICATION_ROOT = Path(sys._MEIPASS)
else:
    APPLICATION_ROOT = Path(__file__).resolve().parent


def get_build_info() -> dict[str, str]:
    """Return build metadata for the current running application."""
    source_path = get_source_path()
    return {
        "version": VERSION,
        "build_date": get_build_datetime(),
        "source_path": str(source_path),
        "executable_path": str(Path(sys.executable).resolve()) if getattr(sys, "frozen", False) else "Source Mode",
        "application_root": str(APPLICATION_ROOT),
        "frozen": str(getattr(sys, "frozen", False)),
    }

BASE_DIR = Path(os.getenv("LOCALAPPDATA", Path.home()) if not IS_ANDROID else Path.home()) / APP_NAME
BASE_DIR.mkdir(parents=True, exist_ok=True)

ASSETS_DIR = APPLICATION_ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
ICON_FILE = ASSETS_DIR / "jarvis_icon.ico"

WEBSITE_SHORTCUTS = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "chatgpt": "https://chat.openai.com",
}

APPLICATION_SHORTCUTS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "vscode": "code",
    "chrome": "chrome",
}

WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_DEFAULT_COORDINATES = {
    "latitude": 40.7128,
    "longitude": -74.0060,
}

MEMORY_FILE = BASE_DIR / "memory_data.json"
SETTINGS_FILE = BASE_DIR / "settings.json"
PREFERENCES_FILE = BASE_DIR / "preferences.json"
LOG_FILE = BASE_DIR / "jarvis.log"

DEFAULT_SETTINGS = {
    "voice_mode": True,
    "wake_word_enabled": True,
    "dark_mode": True,
    "selected_microphone": "",
    "selected_speaker": "",
    "chat_memory_enabled": True,
    "startup_with_windows": False,
    "location": {
        "latitude": WEATHER_DEFAULT_COORDINATES["latitude"],
        "longitude": WEATHER_DEFAULT_COORDINATES["longitude"],
    },
}
