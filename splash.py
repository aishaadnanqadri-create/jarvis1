"""Splash screen module for the JARVIS desktop application."""

import tkinter as tk
from tkinter import ttk


class SplashScreen(tk.Toplevel):
    """Display a simple startup splash screen before the main interface."""

    def __init__(self, parent: tk.Tk, duration: int = 2200) -> None:
        super().__init__(parent)
        self.parent = parent
        self.duration = duration
        self.overrideredirect(True)
        self.configure(bg="#020b16")
        self.width = 540
        self.height = 260
        self.center_window()

        self.label = ttk.Label(
            self,
            text="JARVIS ONLINE",
            foreground="#39ff14",
            background="#020b16",
            font=("Segoe UI", 28, "bold"),
        )
        self.label.pack(expand=True)

        self.line = ttk.Separator(self, orient="horizontal")
        self.line.pack(fill="x", padx=24, pady=8)

        self.sub_label = ttk.Label(
            self,
            text="Initializing holographic interface...",
            foreground="#cbd5e1",
            background="#020b16",
            font=("Segoe UI", 11),
        )
        self.sub_label.pack(pady=(0, 20))

        self.after(self.duration, self.close)

    def center_window(self) -> None:
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width - self.width) / 2)
        y = int((screen_height - self.height) / 2)
        self.geometry(f"{self.width}x{self.height}+{x}+{y}")

    def close(self) -> None:
        self.destroy()
