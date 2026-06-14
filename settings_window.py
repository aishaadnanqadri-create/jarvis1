"""Advanced settings and customization window."""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, messagebox, ttk

from installer import disable_startup, enable_startup
from preferences import PreferencesManager
from voice import get_device_list, get_missing_dependencies


class AdvancedSettingsWindow:
    """Premium settings window with theme customization."""

    def __init__(self, parent: tk.Tk, preferences: PreferencesManager):
        self.parent = parent
        self.preferences = preferences
        self.window = tk.Toplevel(parent)
        self.window.title("JARVIS Settings")
        self.window.geometry("600x700")
        self.window.configure(bg="#0a0e27")

        # Create notebook with tabs
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Voice settings tab
        self.voice_frame = tk.Frame(self.notebook, bg="#0a0e27")
        self.notebook.add(self.voice_frame, text="Voice")
        self._create_voice_settings()

        # Visual settings tab
        self.visual_frame = tk.Frame(self.notebook, bg="#0a0e27")
        self.notebook.add(self.visual_frame, text="Appearance")
        self._create_visual_settings()

        # Animation settings tab
        self.animation_frame = tk.Frame(self.notebook, bg="#0a0e27")
        self.notebook.add(self.animation_frame, text="Animations")
        self._create_animation_settings()

        # Performance settings tab
        self.performance_frame = tk.Frame(self.notebook, bg="#0a0e27")
        self.notebook.add(self.performance_frame, text="Performance")
        self._create_performance_settings()

        # Button frame
        self.button_frame = tk.Frame(self.window, bg="#0a0e27")
        self.button_frame.pack(fill="x", padx=10, pady=10)

        reset_btn = tk.Button(
            self.button_frame,
            text="Reset to Defaults",
            bg="#1a2350",
            fg="#ff6600",
            command=self.reset_settings,
            width=20,
        )
        reset_btn.pack(side="left", padx=5)

        save_btn = tk.Button(
            self.button_frame,
            text="Save & Close",
            bg="#1a2350",
            fg="#39ff14",
            command=self.save_and_close,
            width=20,
        )
        save_btn.pack(side="right", padx=5)

    def _create_voice_settings(self) -> None:
        """Create voice settings controls."""
        voice_label = tk.Label(self.voice_frame, text="Voice Settings", bg="#0a0e27", fg="#00d4ff", font=("Segoe UI", 12, "bold"))
        voice_label.pack(pady=10)

        # Voice mode
        self.voice_mode_var = tk.BooleanVar(value=self.preferences.get("voice_mode", True))
        voice_check = tk.Checkbutton(
            self.voice_frame,
            text="Enable Voice Mode",
            variable=self.voice_mode_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        voice_check.pack(anchor="w", padx=20, pady=5)

        # Wake word enabled
        self.wake_word_var = tk.BooleanVar(value=self.preferences.get("wake_word_enabled", True))
        wake_word_check = tk.Checkbutton(
            self.voice_frame,
            text="Enable Wake Word Detection",
            variable=self.wake_word_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        wake_word_check.pack(anchor="w", padx=20, pady=5)

        # Voice volume
        volume_frame = tk.Frame(self.voice_frame, bg="#0a0e27")
        volume_frame.pack(fill="x", padx=20, pady=10)

        volume_label = tk.Label(volume_frame, text="Voice Volume:", bg="#0a0e27", fg="#00ccff")
        volume_label.pack(side="left")

        self.volume_var = tk.IntVar(value=self.preferences.get("voice_volume", 100))
        volume_scale = tk.Scale(
            volume_frame,
            from_=0,
            to=100,
            variable=self.volume_var,
            bg="#141b33",
            fg="#00d4ff",
            highlightthickness=0,
            orient="horizontal",
        )
        volume_scale.pack(side="right", fill="x", expand=True, padx=10)

        # Microphone selection
        mic_frame = tk.Frame(self.voice_frame, bg="#0a0e27")
        mic_frame.pack(fill="x", padx=20, pady=10)

        mic_label = tk.Label(mic_frame, text="Microphone:", bg="#0a0e27", fg="#00ccff")
        mic_label.pack(side="left")

        devices = get_device_list()
        mic_options = [f"{i}: {name}" for i, name in enumerate(devices[0])]
        self.mic_var = tk.StringVar(value=mic_options[self.preferences.get("selected_microphone", 0)])
        mic_menu = ttk.Combobox(mic_frame, textvariable=self.mic_var, values=mic_options, state="readonly")
        mic_menu.pack(side="right", fill="x", expand=True, padx=10)

        # Speaker selection
        speaker_frame = tk.Frame(self.voice_frame, bg="#0a0e27")
        speaker_frame.pack(fill="x", padx=20, pady=10)

        speaker_label = tk.Label(speaker_frame, text="Speaker:", bg="#0a0e27", fg="#00ccff")
        speaker_label.pack(side="left")

        speaker_options = [f"{i}: {name}" for i, name in enumerate(devices[1])]
        self.speaker_var = tk.StringVar(value=speaker_options[self.preferences.get("selected_speaker", 0)])
        speaker_menu = ttk.Combobox(speaker_frame, textvariable=self.speaker_var, values=speaker_options, state="readonly")
        speaker_menu.pack(side="right", fill="x", expand=True, padx=10)

    def _create_visual_settings(self) -> None:
        """Create visual/appearance settings controls."""
        visual_label = tk.Label(self.visual_frame, text="Appearance Settings", bg="#0a0e27", fg="#00d4ff", font=("Segoe UI", 12, "bold"))
        visual_label.pack(pady=10)

        # Dark mode
        self.dark_mode_var = tk.BooleanVar(value=self.preferences.get("dark_mode", True))
        dark_mode_check = tk.Checkbutton(
            self.visual_frame,
            text="Dark Mode",
            variable=self.dark_mode_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        dark_mode_check.pack(anchor="w", padx=20, pady=5)

        # Color selections
        colors_frame = tk.Frame(self.visual_frame, bg="#0a0e27")
        colors_frame.pack(fill="x", padx=20, pady=20)

        primary_frame = tk.Frame(colors_frame, bg="#0a0e27")
        primary_frame.pack(fill="x", pady=5)

        primary_label = tk.Label(primary_frame, text="Primary Color:", bg="#0a0e27", fg="#00ccff")
        primary_label.pack(side="left")

        self.primary_color_var = tk.StringVar(value=self.preferences.get("primary_color", "#00d4ff"))
        primary_btn = tk.Button(
            primary_frame,
            text="Choose",
            bg=self.primary_color_var.get(),
            fg="#ffffff",
            command=lambda: self._choose_color("Primary", self.primary_color_var),
            width=15,
        )
        primary_btn.pack(side="right", padx=10)

        accent_frame = tk.Frame(colors_frame, bg="#0a0e27")
        accent_frame.pack(fill="x", pady=5)

        accent_label = tk.Label(accent_frame, text="Accent Color:", bg="#0a0e27", fg="#00ccff")
        accent_label.pack(side="left")

        self.accent_color_var = tk.StringVar(value=self.preferences.get("accent_color", "#39ff14"))
        accent_btn = tk.Button(
            accent_frame,
            text="Choose",
            bg=self.accent_color_var.get(),
            fg="#000000",
            command=lambda: self._choose_color("Accent", self.accent_color_var),
            width=15,
        )
        accent_btn.pack(side="right", padx=10)

        # Font size
        font_frame = tk.Frame(self.visual_frame, bg="#0a0e27")
        font_frame.pack(fill="x", padx=20, pady=10)

        font_label = tk.Label(font_frame, text="Font Size:", bg="#0a0e27", fg="#00ccff")
        font_label.pack(side="left")

        self.font_size_var = tk.IntVar(value=self.preferences.get("font_size", 10))
        font_scale = tk.Scale(
            font_frame,
            from_=8,
            to=16,
            variable=self.font_size_var,
            bg="#141b33",
            fg="#00d4ff",
            highlightthickness=0,
            orient="horizontal",
        )
        font_scale.pack(side="right", fill="x", expand=True, padx=10)

    def _create_animation_settings(self) -> None:
        """Create animation settings controls."""
        anim_label = tk.Label(self.animation_frame, text="Animation Settings", bg="#0a0e27", fg="#00d4ff", font=("Segoe UI", 12, "bold"))
        anim_label.pack(pady=10)

        # Enable animations
        self.animations_var = tk.BooleanVar(value=self.preferences.get("enable_animations", True))
        anim_check = tk.Checkbutton(
            self.animation_frame,
            text="Enable Animations",
            variable=self.animations_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        anim_check.pack(anchor="w", padx=20, pady=5)

        # Animation speed
        speed_frame = tk.Frame(self.animation_frame, bg="#0a0e27")
        speed_frame.pack(fill="x", padx=20, pady=10)

        speed_label = tk.Label(speed_frame, text="Animation Speed:", bg="#0a0e27", fg="#00ccff")
        speed_label.pack(side="left")

        self.animation_speed_var = tk.DoubleVar(value=self.preferences.get("animation_speed", 1.0))
        speed_scale = tk.Scale(
            speed_frame,
            from_=0.5,
            to=2.0,
            resolution=0.1,
            variable=self.animation_speed_var,
            bg="#141b33",
            fg="#00d4ff",
            highlightthickness=0,
            orient="horizontal",
        )
        speed_scale.pack(side="right", fill="x", expand=True, padx=10)

        # Particle effects
        self.particle_effects_var = tk.BooleanVar(value=self.preferences.get("particle_effects", True))
        particle_check = tk.Checkbutton(
            self.animation_frame,
            text="Enable Particle Effects",
            variable=self.particle_effects_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        particle_check.pack(anchor="w", padx=20, pady=5)

        # Startup sequence
        self.startup_seq_var = tk.BooleanVar(value=self.preferences.get("show_startup_sequence", True))
        startup_check = tk.Checkbutton(
            self.animation_frame,
            text="Show Startup Sequence",
            variable=self.startup_seq_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        startup_check.pack(anchor="w", padx=20, pady=5)

    def _create_performance_settings(self) -> None:
        """Create performance settings controls."""
        perf_label = tk.Label(self.performance_frame, text="Performance Settings", bg="#0a0e27", fg="#00d4ff", font=("Segoe UI", 12, "bold"))
        perf_label.pack(pady=10)

        # Performance mode
        mode_frame = tk.Frame(self.performance_frame, bg="#0a0e27")
        mode_frame.pack(fill="x", padx=20, pady=10)

        mode_label = tk.Label(mode_frame, text="Performance Mode:", bg="#0a0e27", fg="#00ccff")
        mode_label.pack(side="left")

        self.perf_mode_var = tk.StringVar(value=self.preferences.get("performance_mode", "balanced"))
        mode_menu = ttk.Combobox(
            mode_frame,
            textvariable=self.perf_mode_var,
            values=["performance", "balanced", "quality"],
            state="readonly",
        )
        mode_menu.pack(side="right", fill="x", expand=True, padx=10)

        # Animation FPS
        fps_frame = tk.Frame(self.performance_frame, bg="#0a0e27")
        fps_frame.pack(fill="x", padx=20, pady=10)

        fps_label = tk.Label(fps_frame, text="Animation FPS:", bg="#0a0e27", fg="#00ccff")
        fps_label.pack(side="left")

        self.fps_var = tk.IntVar(value=self.preferences.get("animation_fps", 60))
        fps_scale = tk.Scale(
            fps_frame,
            from_=30,
            to=120,
            resolution=10,
            variable=self.fps_var,
            bg="#141b33",
            fg="#00d4ff",
            highlightthickness=0,
            orient="horizontal",
        )
        fps_scale.pack(side="right", fill="x", expand=True, padx=10)

        # Chat memory
        self.memory_var = tk.BooleanVar(value=self.preferences.get("chat_memory_enabled", True))
        memory_check = tk.Checkbutton(
            self.performance_frame,
            text="Enable Chat Memory",
            variable=self.memory_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        memory_check.pack(anchor="w", padx=20, pady=5)

        # Startup with windows
        self.startup_windows_var = tk.BooleanVar(value=self.preferences.get("startup_with_windows", False))
        startup_windows_check = tk.Checkbutton(
            self.performance_frame,
            text="Startup with Windows",
            variable=self.startup_windows_var,
            bg="#0a0e27",
            fg="#00ccff",
            selectcolor="#0a0e27",
        )
        startup_windows_check.pack(anchor="w", padx=20, pady=5)

    def _choose_color(self, color_name: str, color_var: tk.StringVar) -> None:
        """Open color chooser dialog."""
        color = colorchooser.askcolor(color_var.get(), title=f"Choose {color_name} Color")
        if color[1]:
            color_var.set(color[1])

    def save_and_close(self) -> None:
        """Save all settings and close window."""
        updates = {
            "voice_mode": self.voice_mode_var.get(),
            "wake_word_enabled": self.wake_word_var.get(),
            "voice_volume": self.volume_var.get(),
            "dark_mode": self.dark_mode_var.get(),
            "primary_color": self.primary_color_var.get(),
            "accent_color": self.accent_color_var.get(),
            "font_size": self.font_size_var.get(),
            "enable_animations": self.animations_var.get(),
            "animation_speed": self.animation_speed_var.get(),
            "particle_effects": self.particle_effects_var.get(),
            "show_startup_sequence": self.startup_seq_var.get(),
            "performance_mode": self.perf_mode_var.get(),
            "animation_fps": self.fps_var.get(),
            "chat_memory_enabled": self.memory_var.get(),
            "startup_with_windows": self.startup_windows_var.get(),
        }

        self.preferences.update(updates)
        if updates.get("startup_with_windows"):
            exe_path = Path(sys.executable) if getattr(sys, "frozen", False) else Path(sys.argv[0]).resolve()
            enable_startup(exe_path)
        else:
            disable_startup()

        if hasattr(self.parent, "settings"):
            self.parent.settings.update(updates)
            try:
                self.parent.save_settings()
            except Exception:
                pass

        if hasattr(self.parent, "assistant"):
            try:
                self.parent.assistant.voice.apply_settings(self.parent.settings)
            except Exception as error:
                messagebox.showwarning(
                    "Settings Apply",
                    f"Settings were saved, but some updates could not be applied immediately: {error}",
                )

        messagebox.showinfo("Settings Saved", "Settings have been saved successfully!")
        self.window.destroy()

    def reset_settings(self) -> None:
        """Reset all settings to defaults."""
        if messagebox.askyesno("Reset Settings", "Reset all settings to defaults? This cannot be undone."):
            self.preferences.reset_to_defaults()
            messagebox.showinfo("Settings Reset", "All settings have been reset to defaults!")
            self.window.destroy()
