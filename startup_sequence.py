"""Cinematic JARVIS startup sequence with animations."""

import math
import tkinter as tk
from tkinter import Canvas


class StartupSequence:
    """Displays a cinematic JARVIS startup animation."""

    def __init__(self, parent: tk.Tk):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.attributes("-topmost", True)
        self.window.configure(bg="#0a0e27")

        # Get screen dimensions
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        window_width = 800
        window_height = 600
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.window.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.window.title("JARVIS Startup")
        self.window.resizable(False, False)

        # Canvas for animations
        self.canvas = Canvas(self.window, bg="#0a0e27", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.stage = 0
        self.frame = 0
        self.animation_complete = False

    def start(self) -> None:
        """Start the startup sequence."""
        self._animate()

    def _animate(self) -> None:
        """Main animation loop."""
        self.canvas.delete("all")

        if self.stage == 0:
            self._draw_logo_fade()
        elif self.stage == 1:
            self._draw_holographic_boot()
        elif self.stage == 2:
            self._draw_system_diagnostics()
        elif self.stage == 3:
            self._draw_online_sequence()
        else:
            self.animation_complete = True
            self.window.after(500, self.window.destroy)
            return

        self.frame += 1
        self.window.after(50, self._animate)

    def _draw_logo_fade(self) -> None:
        """Draw animated JARVIS logo fade-in."""
        center_x = 400
        center_y = 150
        max_frames = 60
        progress = min(1.0, self.frame / max_frames)

        alpha = int(255 * progress)

        # Logo text
        logo_text = "◆ JARVIS ◆"
        text_id = self.canvas.create_text(
            center_x,
            center_y,
            text=logo_text,
            fill=f"#{'00ffff' if progress > 0.5 else f'00{int(255*progress*2):02x}ff'}",
            font=("Segoe UI", 48, "bold"),
        )

        # Glow effect
        for i in range(3):
            glow_radius = 50 + i * 20
            glow_alpha = int(100 * (1 - progress) * (1 - i / 3))
            self.canvas.create_oval(
                center_x - glow_radius,
                center_y - glow_radius,
                center_x + glow_radius,
                center_y + glow_radius,
                outline="#0099ff",
                width=2,
            )

        if self.frame > max_frames:
            self.stage = 1
            self.frame = 0

    def _draw_holographic_boot(self) -> None:
        """Draw holographic boot animation."""
        center_x = 400
        center_y = 300
        max_frames = 80
        progress = min(1.0, self.frame / max_frames)

        # Expanding rings
        for ring in range(5):
            ring_radius = 20 + ring * 30 + progress * 100
            ring_alpha = int(200 * (1 - progress))
            self.canvas.create_oval(
                center_x - ring_radius,
                center_y - ring_radius,
                center_x + ring_radius,
                center_y + ring_radius,
                outline="#00d4ff",
                width=2,
            )

        # Rotating segments
        num_segments = 8
        for i in range(num_segments):
            angle = (i / num_segments) * 360 + progress * 360
            angle_rad = math.radians(angle)
            radius = 80
            x = center_x + radius * math.cos(angle_rad)
            y = center_y + radius * math.sin(angle_rad)

            size = 8
            self.canvas.create_oval(x - size, y - size, x + size, y + size, fill="#00ff99", outline="#00ff99")

        # Boot text
        boot_text = f"SYSTEM BOOT... {int(progress * 100)}%"
        self.canvas.create_text(center_x, 450, text=boot_text, fill="#00d4ff", font=("Courier", 12))

        if self.frame > max_frames:
            self.stage = 2
            self.frame = 0

    def _draw_system_diagnostics(self) -> None:
        """Draw system diagnostics animation."""
        max_frames = 60
        progress = min(1.0, self.frame / max_frames)

        # Diagnostic bars
        diagnostics = ["NEURAL_NET", "THERMAL", "AUDIO_SYS", "HOLOGRAM", "VOICE_SYNTH", "MEMORY"]
        bar_height = 30
        start_y = 150

        for idx, diag in enumerate(diagnostics):
            y = start_y + idx * 50
            bar_width = int(300 * progress)

            # Background bar
            self.canvas.create_rectangle(100, y, 400, y + bar_height, fill="#141b33", outline="#00d4ff")

            # Progress bar
            self.canvas.create_rectangle(100, y, 100 + bar_width, y + bar_height, fill="#00ff99")

            # Label
            self.canvas.create_text(420, y + bar_height // 2, text=diag, fill="#00ccff", font=("Courier", 9), anchor="w")

        # Progress text
        self.canvas.create_text(400, 500, text=f"DIAGNOSTICS: {int(progress * 100)}%", fill="#00d4ff", font=("Courier", 12, "bold"))

        if self.frame > max_frames:
            self.stage = 3
            self.frame = 0

    def _draw_online_sequence(self) -> None:
        """Draw JARVIS ONLINE sequence."""
        max_frames = 100
        progress = min(1.0, self.frame / max_frames)

        center_x = 400
        center_y = 300

        # Pulsing core
        pulse_size = 50 + 30 * math.sin(progress * math.pi * 4)
        self.canvas.create_oval(
            center_x - pulse_size,
            center_y - pulse_size,
            center_x + pulse_size,
            center_y + pulse_size,
            fill="#0099ff",
            outline="#00ffff",
            width=2,
        )

        # ONLINE text - appears at 50% progress
        if progress > 0.5:
            text_alpha = progress - 0.5
            self.canvas.create_text(
                center_x,
                center_y + 150,
                text="JARVIS ONLINE",
                fill=f"#{'00ff99' if progress > 0.7 else '00ffcc'}",
                font=("Segoe UI", 36, "bold"),
            )

            # System ready indicator
            self.canvas.create_text(
                center_x,
                center_y + 200,
                text="▸ SYSTEMS READY ◄",
                fill="#39ff14",
                font=("Segoe UI", 14),
            )

        if self.frame > max_frames:
            self.animation_complete = True
            self.window.after(500, self.window.destroy)
            return
