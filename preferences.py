"""Advanced settings and preferences module for JARVIS."""

import json
from pathlib import Path
from typing import Dict, Any


class PreferencesManager:
    """Manages user preferences and settings."""

    DEFAULT_PREFERENCES = {
        # Voice settings
        "voice_mode": True,
        "voice_volume": 100,
        "wake_word_enabled": True,
        "selected_microphone": 0,
        "selected_speaker": 0,
        # Visual settings
        "dark_mode": True,
        "primary_color": "#00d4ff",
        "accent_color": "#39ff14",
        "secondary_color": "#ff6600",
        "font_family": "Segoe UI",
        "font_size": 10,
        # Animation settings
        "enable_animations": True,
        "animation_speed": 1.0,
        "hologram_quality": "high",
        "particle_effects": True,
        # Performance settings
        "performance_mode": "balanced",
        "animation_fps": 60,
        "chat_memory_enabled": True,
        "startup_with_windows": False,
        "show_startup_sequence": True,
        # Display settings
        "fullscreen_on_startup": False,
        "transparency_level": 0.95,
        "window_opacity": 0.95,
        # Location settings
        "location": {"latitude": 0.0, "longitude": 0.0},
    }

    def __init__(self, preferences_file: Path):
        self.preferences_file = preferences_file
        self.preferences = self.DEFAULT_PREFERENCES.copy()
        self.load()

    def load(self) -> None:
        """Load preferences from file."""
        if self.preferences_file.exists():
            try:
                with open(self.preferences_file, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                    self.preferences.update(saved)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading preferences: {e}")
                self.preferences = self.DEFAULT_PREFERENCES.copy()

    def save(self) -> None:
        """Save preferences to file."""
        try:
            with open(self.preferences_file, "w", encoding="utf-8") as f:
                json.dump(self.preferences, f, indent=4)
        except IOError as e:
            print(f"Error saving preferences: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a preference value."""
        return self.preferences.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a preference value."""
        self.preferences[key] = value
        self.save()

    def update(self, updates: Dict[str, Any]) -> None:
        """Update multiple preferences at once."""
        self.preferences.update(updates)
        self.save()

    def reset_to_defaults(self) -> None:
        """Reset all preferences to defaults."""
        self.preferences = self.DEFAULT_PREFERENCES.copy()
        self.save()

    def get_color_scheme(self) -> Dict[str, str]:
        """Get the current color scheme."""
        return {
            "primary": self.get("primary_color", "#00d4ff"),
            "accent": self.get("accent_color", "#39ff14"),
            "secondary": self.get("secondary_color", "#ff6600"),
            "background": "#0a0e27" if self.get("dark_mode", True) else "#f0f0f0",
            "panel_background": "#0f1535" if self.get("dark_mode", True) else "#e8e8e8",
            "text": "#e0e8ff" if self.get("dark_mode", True) else "#000000",
            "text_secondary": "#00ccff" if self.get("dark_mode", True) else "#333333",
        }

    def get_font_settings(self) -> Dict[str, Any]:
        """Get font settings."""
        return {
            "family": self.get("font_family", "Segoe UI"),
            "size": self.get("font_size", 10),
            "title_size": self.get("font_size", 10) + 10,
            "header_size": self.get("font_size", 10) + 4,
        }

    def get_animation_settings(self) -> Dict[str, Any]:
        """Get animation settings."""
        return {
            "enabled": self.get("enable_animations", True),
            "speed": self.get("animation_speed", 1.0),
            "fps": self.get("animation_fps", 60),
            "hologram_quality": self.get("hologram_quality", "high"),
            "particle_effects": self.get("particle_effects", True),
        }

    def get_performance_settings(self) -> Dict[str, Any]:
        """Get performance settings."""
        mode = self.get("performance_mode", "balanced")
        settings = {
            "mode": mode,
            "animation_fps": self.get("animation_fps", 60),
        }

        if mode == "performance":
            settings["animation_fps"] = 30
            settings["particle_effects"] = False
        elif mode == "quality":
            settings["animation_fps"] = 60
            settings["particle_effects"] = True

        return settings
