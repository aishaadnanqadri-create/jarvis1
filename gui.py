"""Graphical user interface for the JARVIS assistant."""

import json
import logging
import math
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from assistant import JarvisAssistant
from config import (
    APP_NAME,
    DEFAULT_SETTINGS,
    LOG_FILE,
    MEMORY_FILE,
    SETTINGS_FILE,
    VERSION,
)
from installer import disable_startup, enable_startup
from voice import get_missing_dependencies

logger = logging.getLogger(__name__)


class JarvisGUI(tk.Tk):
    """Main application window for JARVIS."""

    def __init__(self, assistant: JarvisAssistant) -> None:
        super().__init__()
        self.assistant = assistant
        self.title(f"{APP_NAME} {VERSION}")
        self.geometry("960x700")
        self.configure(bg="#0b1220")
        self.resizable(False, False)
        self.style = ttk.Style(self)
        self.load_settings()
        self.assistant.voice.apply_settings(self.settings)
        self.setup_theme()
        self.create_widgets()
        self.animate_startup_screen()
        self._warn_missing_audio_dependencies()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_closing(self) -> None:
        """Clean up and close the application."""
        if self.animation_id is not None:
            self.after_cancel(self.animation_id)
        self.destroy()

    def load_settings(self) -> None:
        """Load settings from disk or use defaults."""
        if SETTINGS_FILE.exists():
            with SETTINGS_FILE.open("r", encoding="utf-8") as settings_file:
                self.settings = json.load(settings_file)
        else:
            self.settings = DEFAULT_SETTINGS.copy()
        logger.info("Loaded settings: %s", self.settings)

    def save_settings(self) -> None:
        """Save the interface settings back to disk."""
        with SETTINGS_FILE.open("w", encoding="utf-8") as settings_file:
            json.dump(self.settings, settings_file, indent=4)
        logger.info("Saved settings.")

    def setup_theme(self) -> None:
        """Configure the dark futuristic theme for the widgets."""
        self.style.theme_use("clam")
        self.style.configure(
            "TFrame",
            background="#0b1220",
        )
        self.style.configure(
            "TLabel",
            background="#0b1220",
            foreground="#f0f8ff",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Header.TLabel",
            font=("Segoe UI", 16, "bold"),
            foreground="#39ff14",
        )
        self.style.configure(
            "TButton",
            background="#1f2937",
            foreground="#f0f8ff",
            font=("Segoe UI", 11, "bold"),
            borderwidth=0,
            focusthickness=3,
        )
        self.style.map(
            "TButton",
            background=[("active", "#2d3748")],
            foreground=[("active", "#ffffff")],
        )
        self.style.configure("TEntry", fieldbackground="#131c2d", foreground="#e2e8f0")
        self.style.configure("TCheckbutton", background="#0b1220", foreground="#f0f8ff")

    def create_widgets(self) -> None:
        """Build all interface widgets for command input and output with hologram display."""
        self.top_frame = ttk.Frame(self)
        self.top_frame.place(relx=0.02, rely=0.20, relwidth=0.96, relheight=0.08)

        self.status_label = ttk.Label(self.top_frame, text="Awaiting your command, sir.", style="Header.TLabel")
        self.status_label.pack(pady=(2, 2))

        self.command_entry = ttk.Entry(self.top_frame, width=48)
        self.command_entry.pack(pady=4)
        self.command_entry.bind("<Return>", self.handle_text_command)

        self.buttons_frame = ttk.Frame(self.top_frame)
        self.buttons_frame.pack(pady=2, fill="x")

        self.send_button = ttk.Button(self.buttons_frame, text="Send", command=self.handle_text_command)
        self.send_button.pack(side="left", padx=4)

        self.voice_button = ttk.Button(self.buttons_frame, text="Voice Command", command=self.handle_voice_command)
        self.voice_button.pack(side="left", padx=4)

        self.push_to_talk_button = ttk.Button(self.buttons_frame, text="Push to Talk", command=self.handle_push_to_talk)
        self.push_to_talk_button.pack(side="left", padx=4)

        self.settings_button = ttk.Button(self.buttons_frame, text="Settings", command=self.open_settings_window)
        self.settings_button.pack(side="left", padx=4)

        self.voice_state_label = ttk.Label(self.top_frame, text="◆ Idle", font=("Segoe UI", 9, "bold"), foreground="#39ff14")
        self.voice_state_label.pack(pady=(2, 0))

        self.history_frame = ttk.LabelFrame(self, text="Command History")
        self.history_frame.place(relx=0.02, rely=0.30, relwidth=0.45, relheight=0.66)

        self.history_text = tk.Text(self.history_frame, bg="#111827", fg="#d1d5db", wrap="word", state="disabled", font=("Courier", 9))
        self.history_text.pack(fill="both", expand=True, padx=8, pady=8)

        self.output_frame = ttk.LabelFrame(self, text="Assistant Output")
        self.output_frame.place(relx=0.49, rely=0.30, relwidth=0.49, relheight=0.40)

        self.output_text = tk.Text(self.output_frame, bg="#0f172a", fg="#00ff00", wrap="word", state="disabled", font=("Courier", 10))
        self.output_text.pack(fill="both", expand=True, padx=8, pady=8)

        self.system_frame = ttk.LabelFrame(self, text="System Information")
        self.system_frame.place(relx=0.49, rely=0.72, relwidth=0.49, relheight=0.24)

        self.system_label = ttk.Label(self.system_frame, text=self.build_system_summary(), foreground="#00d4ff")
        self.system_label.pack(fill="both", expand=True, padx=8, pady=8)

        self.refresh_system_button = ttk.Button(self.system_frame, text="Refresh Status", command=self.refresh_system_summary)
        self.refresh_system_button.pack(pady=4)

        self.load_history()

        # Create animated hologram canvas AFTER all other widgets are initialized
        self.hologram_frame = tk.Canvas(self, width=200, height=200, bg="#0b1220", highlightthickness=0)
        self.hologram_frame.place(relx=0.5, rely=0.02, anchor="n")
        self.animation_id = None
        self.pulse_angle = 0
        self._draw_hologram()

    def _draw_hologram(self) -> None:
        """Draw animated hologram arc reactor visualization."""
        self.hologram_frame.delete("all")
        self.pulse_angle = (self.pulse_angle + 6) % 360
        
        # Center of hologram
        cx, cy = 100, 100
        radius = 70
        
        # Draw glow effect (multiple concentric circles)
        for i in range(3, 0, -1):
            glow_radius = radius + (i * 8)
            opacity = int(255 * (0.3 - i * 0.08))
            self.hologram_frame.create_oval(
                cx - glow_radius, cy - glow_radius,
                cx + glow_radius, cy + glow_radius,
                outline=f"#{opacity:02x}ff{opacity:02x}", width=1
            )
        
        # Main arc reactor circle
        self.hologram_frame.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            outline="#00ffff", width=2
        )
        
        # Animated rotating arcs (6 segments)
        for seg in range(6):
            angle = (self.pulse_angle + seg * 60) % 360
            angle_rad = math.radians(angle)
            
            x1 = cx + (radius - 10) * math.cos(angle_rad)
            y1 = cy + (radius - 10) * math.sin(angle_rad)
            x2 = cx + radius * math.cos(angle_rad)
            y2 = cy + radius * math.sin(angle_rad)
            
            self.hologram_frame.create_line(x1, y1, x2, y2, fill="#39ff14", width=2)
        
        # Pulsing center dot
        pulse = 8 + 4 * math.sin(math.radians(self.pulse_angle))
        self.hologram_frame.create_oval(
            cx - pulse, cy - pulse,
            cx + pulse, cy + pulse,
            fill="#00ffff", outline="#00ffff"
        )
        
        # Cross-hair at center
        self.hologram_frame.create_line(cx - 20, cy, cx + 20, cy, fill="#00ffff", width=1)
        self.hologram_frame.create_line(cx, cy - 20, cx, cy + 20, fill="#00ffff", width=1)
        
        # Status indicator (ring)
        status_color = "#39ff14" if self.voice_state_label.cget("foreground") == "#39ff14" else "#ff6600"
        self.hologram_frame.create_oval(
            cx - (radius + 15), cy - (radius + 15),
            cx + (radius + 15), cy + (radius + 15),
            outline=status_color, width=1
        )
        
        self.animation_id = self.after(50, self._draw_hologram)

    def animate_startup_screen(self) -> None:
        """Animate the startup welcome message and then reset the interface."""
        self.status_label.config(text="JARVIS INITIALIZING...", foreground="#ff6600")
        self.after(1000, lambda: self.status_label.config(text="Good evening, sir. JARVIS is online.", foreground="#39ff14"))
        self.after(3500, lambda: self.status_label.config(text="Awaiting your command, sir.", foreground="#39ff14"))
        logger.info("Startup animation displayed")

    def _warn_missing_audio_dependencies(self) -> None:
        missing = get_missing_dependencies()
        if missing:
            message = (
                "Some voice dependencies are missing: " + ", ".join(missing) + ".\n"
                "Install them using pip and restart JARVIS."
            )
            logger.warning(message)
            messagebox.showwarning("Voice dependencies missing", message)

    def log_command(self, entry: str) -> None:
        """Append a command or response to the command history widget."""
        self.history_text.config(state="normal")
        self.history_text.insert("end", f"{entry}\n")
        self.history_text.see("end")
        self.history_text.config(state="disabled")

    def write_output(self, text: str) -> None:
        """Display assistant output in the output panel."""
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("end", text)
        self.output_text.config(state="disabled")

    def handle_text_command(self, event: object = None) -> None:
        """Process the text entered by the user."""
        command = self.command_entry.get().strip()
        if not command:
            return
        self.command_entry.delete(0, "end")
        self.log_command(f"You: {command}")
        logger.info("Text command submitted: %s", command)

        response = self.assistant.process_text_command(command)
        self.log_command(f"JARVIS: {response}")
        self.write_output(response)
        self.status_label.config(text="Command executed.")
        if self.assistant.voice.voice_mode_enabled:
            try:
                self.assistant.speak_response(response)
            except Exception as error:
                self.status_label.config(text=str(error))

    def handle_voice_command(self) -> None:
        """Start a voice command thread so the UI stays responsive."""
        self.status_label.config(text="Listening for the wake word Jarvis...")
        self.voice_state_label.config(text="◆ Listening", foreground="#00ffff")
        thread = threading.Thread(target=self._voice_thread, args=(False,), daemon=True)
        thread.start()

    def handle_push_to_talk(self) -> None:
        """Start a direct push-to-talk session."""
        self.status_label.config(text="Push-to-talk active. Please speak now.")
        self.voice_state_label.config(text="◆ Listening", foreground="#00ffff")
        thread = threading.Thread(target=self._voice_thread, args=(True,), daemon=True)
        thread.start()

    def _voice_thread(self, bypass_wake_word: bool = False) -> None:
        self.voice_state_label.config(text="◆ Processing", foreground="#ff6600")
        try:
            response = self.assistant.process_voice_command(bypass_wake_word=bypass_wake_word)
        except Exception as error:
            response = str(error)
            logger.exception("Voice command processing failed: %s", error)
        finally:
            self.voice_state_label.config(text="◆ Idle", foreground="#39ff14")

        self.log_command(f"JARVIS: {response}")
        self.write_output(response)
        self.status_label.config(text="Awaiting your command, sir.")
        if self.assistant.voice.voice_mode_enabled and response:
            try:
                self.assistant.speak_response(response)
            except Exception as error:
                self.status_label.config(text=str(error))

    def build_system_summary(self) -> str:
        """Build a short static summary for the system information panel."""
        return "Use the command input to request CPU, RAM, battery, or weather." 

    def refresh_system_summary(self) -> None:
        """Refresh the static system summary text."""
        self.system_label.config(text=self.build_system_summary())
        self.status_label.config(text="System status refreshed.")
        logger.info("System summary refreshed")

    def load_history(self) -> None:
        """Load recent conversation memory into the history window."""
        if MEMORY_FILE.exists():
            with MEMORY_FILE.open("r", encoding="utf-8") as memory_file:
                data = json.load(memory_file)
            conversations = data.get("conversations", [])[-10:]
            for entry in conversations:
                self.log_command(f"You: {entry.get('user')}")
                self.log_command(f"JARVIS: {entry.get('assistant')}")

    def open_settings_window(self) -> None:
        """Display a settings panel for voice and appearance toggles."""
        settings_window = tk.Toplevel(self)
        settings_window.title("Settings")
        settings_window.geometry("520x420")
        settings_window.configure(bg="#0b1220")

        voice_var = tk.BooleanVar(value=self.settings.get("voice_mode", True))
        wake_word_var = tk.BooleanVar(value=self.settings.get("wake_word_enabled", True))
        dark_mode_var = tk.BooleanVar(value=self.settings.get("dark_mode", True))

        ttk.Checkbutton(settings_window, text="Voice mode enabled", variable=voice_var).pack(pady=12, anchor="w", padx=16)
        ttk.Checkbutton(settings_window, text="Wake word enabled", variable=wake_word_var).pack(pady=12, anchor="w", padx=16)
        ttk.Checkbutton(settings_window, text="Dark theme enabled", variable=dark_mode_var).pack(pady=12, anchor="w", padx=16)

        microphone_label = ttk.Label(settings_window, text="Selected microphone:")
        microphone_label.pack(pady=(12, 0), anchor="w", padx=16)
        mic_names = self.assistant.voice.get_input_device_names() or ["No microphone found"]
        default_mic = self.settings.get("selected_microphone") or mic_names[0]
        if default_mic not in mic_names:
            default_mic = mic_names[0]
        self.selected_microphone = tk.StringVar(value=default_mic)
        microphone_menu = ttk.OptionMenu(settings_window, self.selected_microphone, self.selected_microphone.get(), *mic_names)
        microphone_menu.pack(pady=4, anchor="w", padx=16, fill="x")

        speaker_label = ttk.Label(settings_window, text="Selected speaker:")
        speaker_label.pack(pady=(12, 0), anchor="w", padx=16)
        speaker_names = self.assistant.voice.get_output_device_names() or ["No speaker found"]
        default_speaker = self.settings.get("selected_speaker") or speaker_names[0]
        if default_speaker not in speaker_names:
            default_speaker = speaker_names[0]
        self.selected_speaker = tk.StringVar(value=default_speaker)
        speaker_menu = ttk.OptionMenu(settings_window, self.selected_speaker, self.selected_speaker.get(), *speaker_names)
        speaker_menu.pack(pady=4, anchor="w", padx=16, fill="x")

        microphone_test_button = ttk.Button(settings_window, text="Test Microphone", command=self._test_microphone)
        microphone_test_button.pack(pady=12, anchor="w", padx=16)
        speaker_test_button = ttk.Button(settings_window, text="Test Speaker", command=self._test_speaker)
        speaker_test_button.pack(pady=4, anchor="w", padx=16)

        startup_var = tk.BooleanVar(value=self.settings.get("startup_with_windows", False))

        ttk.Checkbutton(settings_window, text="Start with Windows", variable=startup_var).pack(pady=12, anchor="w", padx=16)

        def save_preferences() -> None:
            self.settings["voice_mode"] = voice_var.get()
            self.settings["wake_word_enabled"] = wake_word_var.get()
            self.settings["dark_mode"] = dark_mode_var.get()
            self.settings["selected_microphone"] = self.selected_microphone.get()
            self.settings["selected_speaker"] = self.selected_speaker.get()
            self.settings["startup_with_windows"] = startup_var.get()
            self.save_settings()
            self.assistant.voice.apply_settings(self.settings)
            if startup_var.get():
                enable_startup(Path(sys.executable) if getattr(sys, "frozen", False) else Path().resolve())
            else:
                disable_startup()
            settings_window.destroy()
            self.status_label.config(text="Settings updated.")
            logger.info("Settings updated: %s", self.settings)

        save_button = ttk.Button(settings_window, text="Save Settings", command=save_preferences)
        save_button.pack(pady=24)

    def _test_microphone(self) -> None:
        try:
            result = self.assistant.voice.test_microphone()
            messagebox.showinfo("Microphone Test", result)
            self.status_label.config(text="Microphone test passed.")
        except Exception as error:
            logger.exception("Microphone test error: %s", error)
            messagebox.showerror("Microphone Test Failed", str(error))
            self.status_label.config(text="Microphone test failed.")

    def _test_speaker(self) -> None:
        try:
            result = self.assistant.voice.test_speaker()
            messagebox.showinfo("Speaker Test", result)
            self.status_label.config(text="Speaker test passed.")
        except Exception as error:
            logger.exception("Speaker test error: %s", error)
            messagebox.showerror("Speaker Test Failed", str(error))
            self.status_label.config(text="Speaker test failed.")
