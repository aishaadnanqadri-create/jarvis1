"""Real-time voice waveform and spectrum visualization."""

import math
import tkinter as tk
from collections import deque
from typing import List


class VoiceVisualizer:
    """Real-time audio waveform and frequency spectrum visualization."""

    def __init__(self, canvas: tk.Canvas, center_x: int, center_y: int, radius: int = 100):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.waveform = deque(maxlen=128)
        self.spectrum = [0.0] * 32
        self.state = "idle"
        self.animation_frame = 0

    def update_waveform(self, samples: List[float]) -> None:
        """Update waveform data from audio samples."""
        for sample in samples:
            self.waveform.append(min(1.0, max(-1.0, sample)))

    def update_spectrum(self, frequencies: List[float]) -> None:
        """Update spectrum data from frequency analysis."""
        self.spectrum = [min(1.0, max(0.0, f)) for f in frequencies[:32]]

    def set_state(self, state: str) -> None:
        """Set visualizer state: idle, listening, processing, speaking."""
        self.state = state

    def draw(self) -> None:
        """Render the voice visualization."""
        self.canvas.delete("visualizer")
        self.animation_frame += 1

        if self.state == "listening":
            self._draw_listening_spectrum()
        elif self.state == "speaking":
            self._draw_speaking_waveform()
        elif self.state == "processing":
            self._draw_processing_bars()
        else:
            self._draw_idle_animation()

    def _draw_listening_spectrum(self) -> None:
        """Draw circular spectrum during listening."""
        num_bars = 32
        for i in range(num_bars):
            angle = (i / num_bars) * 360
            value = self.spectrum[i] if i < len(self.spectrum) else 0
            bar_height = value * 60 + 10

            angle_rad = math.radians(angle)
            x1 = self.center_x + self.radius * math.cos(angle_rad)
            y1 = self.center_y + self.radius * math.sin(angle_rad)
            x2 = self.center_x + (self.radius + bar_height) * math.cos(angle_rad)
            y2 = self.center_y + (self.radius + bar_height) * math.sin(angle_rad)

            color = "#00ff99" if value > 0.3 else "#00ccff"
            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=2, tags="visualizer")

    def _draw_speaking_waveform(self) -> None:
        """Draw waveform during speaking."""
        if not self.waveform:
            return

        points = []
        for i, sample in enumerate(self.waveform):
            x = self.center_x - self.radius + (i / len(self.waveform)) * (self.radius * 2)
            y = self.center_y + sample * 40
            points.append((x, y))

        if len(points) > 1:
            for i in range(len(points) - 1):
                color = "#00ffff" if i % 2 == 0 else "#00ff99"
                self.canvas.create_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], fill=color, width=1, tags="visualizer")

    def _draw_processing_bars(self) -> None:
        """Draw animated bars during processing."""
        num_bars = 16
        for i in range(num_bars):
            phase = (self.animation_frame + i * 2) % (num_bars * 2)
            height = 30 + 20 * math.sin(phase / num_bars * math.pi)

            angle = (i / num_bars) * 360
            angle_rad = math.radians(angle)
            x1 = self.center_x + self.radius * math.cos(angle_rad)
            y1 = self.center_y + self.radius * math.sin(angle_rad)
            x2 = self.center_x + (self.radius + height) * math.cos(angle_rad)
            y2 = self.center_y + (self.radius + height) * math.sin(angle_rad)

            self.canvas.create_line(x1, y1, x2, y2, fill="#ff6600", width=2, tags="visualizer")

    def _draw_idle_animation(self) -> None:
        """Draw subtle idle animation."""
        phase = (self.animation_frame / 20) % (2 * math.pi)
        num_segments = 12

        for i in range(num_segments):
            angle = (i / num_segments) * 360
            distance = self.radius + 10 + 5 * math.sin(phase + i)

            angle_rad = math.radians(angle)
            x = self.center_x + distance * math.cos(angle_rad)
            y = self.center_y + distance * math.sin(angle_rad)

            size = 2
            self.canvas.create_oval(x - size, y - size, x + size, y + size, fill="#0099ff", outline="#0099ff", tags="visualizer")
