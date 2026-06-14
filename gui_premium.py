"""Premium futuristic JARVIS operating system interface."""

import json
import logging
import math
import os
import psutil
import sys
import textwrap
import threading
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

from assistant import JarvisAssistant
from config import (
    APP_NAME,
    DEFAULT_SETTINGS,
    DEFAULT_WAKE_WORD,
    LOG_FILE,
    MEMORY_FILE,
    PREFERENCES_FILE,
    SETTINGS_FILE,
    VERSION,
    get_build_info,
)
from hologram import HologramCore
from installer import disable_startup, enable_startup
from preferences import PreferencesManager
from settings_window import AdvancedSettingsWindow
from tray import TrayIcon
from voice import get_missing_dependencies
from voice_visualizer import VoiceVisualizer
from wake_word_listener import WakeWordListener

logger = logging.getLogger(__name__)


class PremiumJarvisGUI(tk.Tk):
    """Premium AI OS interface for JARVIS."""

    def __init__(self, assistant: JarvisAssistant) -> None:
        super().__init__()
        self.assistant = assistant
        self.title(f"{APP_NAME} {VERSION}")
        self.configure(bg="#0a0e27")

        # Initialize preferences manager
        self.preferences = PreferencesManager(PREFERENCES_FILE)

        self.load_settings()
        self.setup_window_state()
        self.assistant.voice.apply_settings(self.settings)
        self.setup_theme()

        # Core visualization objects
        self.hologram = None
        self.voice_visualizer = None
        self.animation_running = False
        self.animation_id = None

        self.create_ui()
        self.start_animations()
        self._warn_missing_audio_dependencies()

        self.quitting = False
        self.wake_listener = WakeWordListener(self.assistant.voice, self.on_wake_word_detected)
        self.wake_listener.start()

        if getattr(sys, "frozen", False) and self.settings.get("startup_with_windows", False):
            self.withdraw()
            try:
                exe_path = Path(sys.executable)
                enable_startup(exe_path)
            except Exception as error:
                logger.exception("Failed to enable windows startup shortcut: %s", error)

        self.tray_icon = TrayIcon(self, self._tray_action)
        self.tray_icon.start()

        self.protocol("WM_DELETE_WINDOW", self.hide_window)

    def load_settings(self) -> None:
        """Load settings from disk or use defaults."""
        if SETTINGS_FILE.exists():
            with SETTINGS_FILE.open("r", encoding="utf-8") as f:
                self.settings = json.load(f)
        else:
            self.settings = DEFAULT_SETTINGS.copy()

        # Load window state
        self.window_state_data = self.settings.get("window_state", {"width": 1400, "height": 900, "x": 100, "y": 100, "maximized": False})

    def save_settings(self) -> None:
        """Save settings to disk."""
        self.settings["window_state"] = self.window_state_data
        with SETTINGS_FILE.open("w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=4)

    def setup_window_state(self) -> None:
        """Setup window state and fullscreen support."""
        state = self.window_state_data
        self.geometry(f"{state['width']}x{state['height']}+{state['x']}+{state['y']}")

        if state.get("maximized", False):
            self.state("zoomed")

        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.exit_fullscreen)
        self.is_fullscreen = False

    def toggle_fullscreen(self, event=None) -> None:
        """Toggle fullscreen mode."""
        self.is_fullscreen = not self.is_fullscreen
        self.attributes("-fullscreen", self.is_fullscreen)

    def exit_fullscreen(self, event=None) -> None:
        """Exit fullscreen mode."""
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.attributes("-fullscreen", False)

    def setup_theme(self) -> None:
        """Configure premium dark theme."""
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        bg_color = "#0a0e27"
        fg_color = "#e0e8ff"
        accent_color = "#00d4ff"

        self.style.configure("TFrame", background=bg_color)
        self.style.configure("TLabel", background=bg_color, foreground=fg_color, font=("Segoe UI", 10))
        self.style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground=accent_color)
        self.style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), foreground=accent_color)
        self.style.configure("TButton", background="#1a2350", foreground=fg_color, font=("Segoe UI", 10, "bold"), borderwidth=0)
        self.style.map("TButton", background=[("active", "#2a3560")], foreground=[("active", "#00ffff")])
        self.style.configure("TEntry", fieldbackground="#141b33", foreground=fg_color, font=("Segoe UI", 10))
        self.style.configure("TText", background="#141b33", foreground=fg_color)

    def create_ui(self) -> None:
        """Create the premium UI layout."""
        # Create main frame containers
        self.top_bar = tk.Frame(self, bg="#0f1535", height=60)
        self.top_bar.pack(fill="x", side="top")
        self.top_bar.pack_propagate(False)

        main_content = tk.Frame(self, bg="#0a0e27")
        main_content.pack(fill="both", expand=True)

        # Left panel
        self.left_panel = tk.Frame(main_content, bg="#0f1535", width=250)
        self.left_panel.pack(side="left", fill="both")
        self.left_panel.pack_propagate(False)

        # Center area with hologram
        self.center_area = tk.Frame(main_content, bg="#0a0e27")
        self.center_area.pack(side="left", fill="both", expand=True)

        # Right panel
        self.right_panel = tk.Frame(main_content, bg="#0f1535", width=250)
        self.right_panel.pack(side="right", fill="both")
        self.right_panel.pack_propagate(False)

        # Bottom input panel
        self.bottom_panel = tk.Frame(self, bg="#0f1535", height=100)
        self.bottom_panel.pack(fill="x", side="bottom")
        self.bottom_panel.pack_propagate(False)

        self._create_top_bar()
        self._create_left_panel()
        self._create_center_area()
        self._create_right_panel()
        self._create_bottom_panel()

    def _create_top_bar(self) -> None:
        """Create top status bar with time and controls."""
        # JARVIS logo
        logo_label = tk.Label(self.top_bar, text="◆ JARVIS", bg="#0f1535", fg="#00d4ff", font=("Segoe UI", 16, "bold"))
        logo_label.pack(side="left", padx=20, pady=10)

        # Time and date
        self.time_label = tk.Label(self.top_bar, text="", bg="#0f1535", fg="#00d4ff", font=("Segoe UI", 10))
        self.time_label.pack(side="left", padx=10)

        # System status
        self.status_label = tk.Label(self.top_bar, text="ONLINE", bg="#0f1535", fg="#39ff14", font=("Segoe UI", 10, "bold"))
        self.status_label.pack(side="left", padx=10)

        # Right-side controls
        fullscreen_btn = tk.Button(
            self.top_bar,
            text="⛶",
            bg="#1a2350",
            fg="#00d4ff",
            font=("Segoe UI", 12),
            command=self.toggle_fullscreen,
            width=2,
            borderwidth=0,
        )
        fullscreen_btn.pack(side="right", padx=5, pady=8)

        settings_btn = tk.Button(
            self.top_bar,
            text="⚙",
            bg="#1a2350",
            fg="#00d4ff",
            font=("Segoe UI", 12),
            command=self.open_settings,
            width=2,
            borderwidth=0,
        )
        settings_btn.pack(side="right", padx=5, pady=8)

    def _create_left_panel(self) -> None:
        """Create left panel with conversation history."""
        title = tk.Label(self.left_panel, text="HISTORY", bg="#0f1535", fg="#00d4ff", font=("Segoe UI", 11, "bold"))
        title.pack(fill="x", padx=10, pady=10)

        # Conversation history
        history_frame = tk.Frame(self.left_panel, bg="#0a0e27", borderwidth=1, relief="solid")
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.history_text = tk.Text(history_frame, bg="#141b33", fg="#00ff99", wrap="word", font=("Courier", 8), height=20)
        self.history_text.pack(fill="both", expand=True, padx=2, pady=2)

        scrollbar = tk.Scrollbar(history_frame, command=self.history_text.yview, bg="#0f1535")
        scrollbar.pack(side="right", fill="y")
        self.history_text.config(yscrollcommand=scrollbar.set)

    def _create_center_area(self) -> None:
        """Create center area with hologram and visualizer."""
        # Main hologram canvas
        self.hologram_canvas = tk.Canvas(self.center_area, bg="#0a0e27", highlightthickness=0)
        self.hologram_canvas.pack(fill="both", expand=True, padx=20, pady=20)

        self.hologram = HologramCore(self.hologram_canvas, 400, 200, radius=80)
        self.voice_visualizer = VoiceVisualizer(self.hologram_canvas, 400, 200, radius=120)

        # Status text
        self.center_status = tk.Label(self.center_area, text="READY", bg="#0a0e27", fg="#39ff14", font=("Segoe UI", 12, "bold"))
        self.center_status.pack(pady=10)

    def _create_right_panel(self) -> None:
        """Create right panel with system information."""
        title = tk.Label(self.right_panel, text="SYSTEM", bg="#0f1535", fg="#00d4ff", font=("Segoe UI", 11, "bold"))
        title.pack(fill="x", padx=10, pady=10)

        # System info frame
        info_frame = tk.Frame(self.right_panel, bg="#0f1535")
        info_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.cpu_label = tk.Label(info_frame, text="CPU: --% ", bg="#0f1535", fg="#00ccff", font=("Courier", 9))
        self.cpu_label.pack(anchor="w", pady=5)

        self.ram_label = tk.Label(info_frame, text="RAM: --% ", bg="#0f1535", fg="#00ccff", font=("Courier", 9))
        self.ram_label.pack(anchor="w", pady=5)

        self.battery_label = tk.Label(info_frame, text="BAT: --% ", bg="#0f1535", fg="#00ccff", font=("Courier", 9))
        self.battery_label.pack(anchor="w", pady=5)

        self.network_label = tk.Label(info_frame, text="NET: ONLINE", bg="#0f1535", fg="#39ff14", font=("Courier", 9))
        self.network_label.pack(anchor="w", pady=5)

        build_info = get_build_info()
        build_source_label = "EXE" if build_info["frozen"] == "True" else "SRC"
        short_source = textwrap.shorten(build_info["source_path"], width=38, placeholder="...")

        self.version_label = tk.Label(info_frame, text=f"VER: {build_info['version']}", bg="#0f1535", fg="#00ccff", font=("Courier", 9))
        self.version_label.pack(anchor="w", pady=5)

        self.build_date_label = tk.Label(info_frame, text=f"BUILD: {build_info['build_date']}", bg="#0f1535", fg="#00ccff", font=("Courier", 9))
        self.build_date_label.pack(anchor="w", pady=5)

        self.source_path_label = tk.Label(
            info_frame,
            text=f"{build_source_label}: {short_source}",
            bg="#0f1535",
            fg="#00ccff",
            font=("Courier", 8),
            wraplength=220,
            justify="left",
        )
        self.source_path_label.pack(anchor="w", pady=5)

    def _create_bottom_panel(self) -> None:
        """Create bottom input panel."""
        # Input frame
        input_frame = tk.Frame(self.bottom_panel, bg="#0f1535")
        input_frame.pack(fill="both", expand=True, padx=20, pady=15)

        self.input_entry = tk.Entry(input_frame, bg="#141b33", fg="#00d4ff", font=("Segoe UI", 11), insertbackground="#00d4ff")
        self.input_entry.pack(fill="x", padx=10, pady=5)
        self.input_entry.bind("<Return>", self.handle_text_command)

        # Button frame
        btn_frame = tk.Frame(self.bottom_panel, bg="#0f1535")
        btn_frame.pack(fill="x", padx=20, pady=5)

        voice_btn = tk.Button(btn_frame, text="🎤 VOICE", bg="#1a2350", fg="#00d4ff", command=self.handle_voice_command, width=15)
        voice_btn.pack(side="left", padx=5)

        ptt_btn = tk.Button(btn_frame, text="📡 PUSH-TO-TALK", bg="#1a2350", fg="#00d4ff", command=self.handle_push_to_talk, width=15)
        ptt_btn.pack(side="left", padx=5)

        send_btn = tk.Button(btn_frame, text="⤴ SEND", bg="#1a2350", fg="#39ff14", command=self.handle_text_command, width=15)
        send_btn.pack(side="left", padx=5)

    def update_system_info(self) -> None:
        """Update system information display."""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            self.cpu_label.config(text=f"CPU: {cpu_percent:.0f}%")

            ram = psutil.virtual_memory()
            self.ram_label.config(text=f"RAM: {ram.percent:.0f}%")

            battery = psutil.sensors_battery()
            if battery:
                self.battery_label.config(text=f"BAT: {battery.percent:.0f}%")

            # Update time
            now = datetime.now()
            self.time_label.config(text=now.strftime("%H:%M:%S  %d/%m/%Y"))
        except Exception as e:
            logger.exception("Error updating system info: %s", e)

    def start_animations(self) -> None:
        """Start animation loop."""
        self.animation_running = True
        self._animate()

    def _animate(self) -> None:
        """Main animation loop."""
        if not self.animation_running:
            return

        self.update_system_info()

        if self.hologram:
            self.hologram.update()
            self.hologram.draw()

        if self.voice_visualizer:
            self.voice_visualizer.draw()

        self.animation_id = self.after(50, self._animate)

    def handle_text_command(self, event=None) -> None:
        """Process text command."""
        command = self.input_entry.get().strip()
        if not command:
            return

        self.input_entry.delete(0, "end")
        self.log_history(f"You: {command}")

        self.center_status.config(text="PROCESSING...", fg="#ff6600")
        self.hologram.set_state("processing")

        def process():
            response = self.assistant.process_text_command(command)
            self.log_history(f"JARVIS: {response}")
            self.center_status.config(text="READY", fg="#39ff14")
            self.hologram.set_state("idle")

            if self.assistant.voice.voice_mode_enabled:
                try:
                    self.assistant.speak_response(response)
                except Exception as e:
                    logger.exception("TTS error: %s", e)

        threading.Thread(target=process, daemon=True).start()

    def handle_voice_command(self) -> None:
        """Start voice command."""
        self.center_status.config(text="LISTENING...", fg="#00d4ff")
        self.hologram.set_state("listening")

        def voice_thread():
            try:
                response = self.assistant.process_voice_command(bypass_wake_word=False)
                self.log_history(f"JARVIS: {response}")
                self.center_status.config(text="READY", fg="#39ff14")
                self.hologram.set_state("idle")

                if self.assistant.voice.voice_mode_enabled:
                    self.hologram.set_state("speaking")
                    self.assistant.speak_response(response)
                    self.hologram.set_state("idle")
            except Exception as e:
                logger.exception("Voice command error: %s", e)
                self.center_status.config(text="ERROR", fg="#ff3333")
                self.hologram.set_state("idle")

        threading.Thread(target=voice_thread, daemon=True).start()

    def handle_push_to_talk(self) -> None:
        """Start push-to-talk."""
        self.center_status.config(text="LISTENING...", fg="#00d4ff")
        self.hologram.set_state("listening")

        def ptt_thread():
            try:
                response = self.assistant.process_voice_command(bypass_wake_word=True)
                self.log_history(f"JARVIS: {response}")
                self.center_status.config(text="READY", fg="#39ff14")
                self.hologram.set_state("idle")

                if self.assistant.voice.voice_mode_enabled:
                    self.hologram.set_state("speaking")
                    self.assistant.speak_response(response)
                    self.hologram.set_state("idle")
            except Exception as e:
                logger.exception("Push-to-talk error: %s", e)
                self.center_status.config(text="ERROR", fg="#ff3333")
                self.hologram.set_state("idle")

        threading.Thread(target=ptt_thread, daemon=True).start()

    def log_history(self, text: str) -> None:
        """Log to conversation history."""
        self.history_text.config(state="normal")
        self.history_text.insert("end", f"{text}\n")
        self.history_text.see("end")
        self.history_text.config(state="disabled")

    def open_settings(self) -> None:
        """Open advanced settings window."""
        AdvancedSettingsWindow(self, self.preferences)

    def _warn_missing_audio_dependencies(self) -> None:
        missing = get_missing_dependencies()
        if missing:
            message = f"Missing dependencies: {', '.join(missing)}"
            messagebox.showwarning("Audio Dependencies", message)
            logger.warning(message)

    def on_closing(self) -> None:
        """Perform a full shutdown of JARVIS."""
        self.quitting = True
        self.animation_running = False
        if self.animation_id:
            self.after_cancel(self.animation_id)

        if hasattr(self, "wake_listener"):
            self.wake_listener.stop()

        if hasattr(self, "tray_icon") and getattr(self.tray_icon, "icon", None):
            try:
                self.tray_icon.icon.stop()
            except Exception:
                pass

        # Save window state
        if self.is_fullscreen:
            self.toggle_fullscreen()

        self.window_state_data = {
            "width": self.winfo_width(),
            "height": self.winfo_height(),
            "x": self.winfo_x(),
            "y": self.winfo_y(),
            "maximized": self.state() == "zoomed",
        }
        self.save_settings()
        self.destroy()

    def show_window(self) -> None:
        """Show and focus the main window."""
        if not self.winfo_viewable() or self.state() in ("iconic", "withdrawn"):
            self.deiconify()
        self.lift()
        self.attributes("-topmost", True)
        self.focus_force()
        self.after(100, lambda: self.attributes("-topmost", False))

    def hide_window(self) -> None:
        """Hide the main window to the system tray and keep listening."""
        if self.quitting:
            return
        self.withdraw()
        self.center_status.config(text="JARVIS is running in the tray", fg="#00ff99")

    def _shutdown(self) -> None:
        """Shutdown the app from the tray menu."""
        self.on_closing()

    def _tray_action(self, restart: bool = False) -> None:
        if restart:
            self._restart_app()

    def _restart_app(self) -> None:
        """Restart the application from the current executable."""
        try:
            self.on_closing()
            os.execv(sys.executable, [sys.executable] + sys.argv)
        except Exception as error:
            logger.exception("Unable to restart JARVIS: %s", error)

    def on_wake_word_detected(self, phrase: str) -> None:
        """React to a wake word detection event."""
        self.after(0, self._handle_wake_word_detected, phrase)

    def _handle_wake_word_detected(self, phrase: str) -> None:
        logger.info("Wake word callback received: %s", phrase)
        self.show_window()
        self.center_status.config(text="WAKE WORD DETECTED", fg="#00ffff")
        self.hologram.set_state("listening")
        self.log_history(f"[Wake word detected] {phrase}")

        def wake_command_thread():
            self._process_wake_phrase(phrase)

        threading.Thread(target=wake_command_thread, daemon=True).start()

    def _process_wake_phrase(self, phrase: str) -> None:
        self.wake_listener.pause()
        self.center_status.config(text="AWAITING COMMAND...", fg="#00ffff")

        command = self._extract_following_command(phrase)
        response = ""

        try:
            if command:
                logger.info("Processing command from wake phrase: %s", command)
                self.log_history(f"You: {command}")
                response = self.assistant.process_text_command(command)
            else:
                prompt = "Yes, sir. What can I do for you?"
                self.log_history(f"JARVIS: {prompt}")
                if self.assistant.voice.voice_mode_enabled:
                    try:
                        self.assistant.speak_response(prompt)
                    except Exception as e:
                        logger.exception("TTS error during wake prompt: %s", e)
                try:
                    followup_phrase = self.assistant.voice.listen(timeout=8, phrase_time_limit=7)
                    if followup_phrase:
                        self.log_history(f"You: {followup_phrase}")
                        response = self.assistant.process_text_command(followup_phrase)
                    else:
                        response = "I did not catch your command. Please say it again."
                except Exception as error:
                    logger.exception("Listening after wake word failed: %s", error)
                    response = str(error)

            self.log_history(f"JARVIS: {response}")
            self.center_status.config(text="READY", fg="#39ff14")
            self.hologram.set_state("idle")
            if self.assistant.voice.voice_mode_enabled and response:
                try:
                    self.assistant.speak_response(response)
                except Exception as e:
                    logger.exception("TTS error after command: %s", e)
        finally:
            self.wake_listener.resume()

    def _extract_following_command(self, phrase: str) -> str:
        lower_phrase = phrase.lower()
        wake_phrase = DEFAULT_WAKE_WORD.lower()
        index = lower_phrase.find(wake_phrase)
        if index >= 0:
            return phrase[index + len(wake_phrase) :].strip()
        return phrase.strip()
