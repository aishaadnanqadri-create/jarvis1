"""Advanced 3D holographic core visualization for JARVIS."""

import math
import tkinter as tk
from typing import Optional, Tuple


class HologramCore:
    """Renders a premium 3D holographic AI core with animations."""

    def __init__(self, canvas: tk.Canvas, center_x: int, center_y: int, radius: int = 80):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.rotation = 0
        self.pulse = 0
        self.energy_rings = [{"angle": 0, "speed": 1.2}, {"angle": 120, "speed": 0.8}, {"angle": 240, "speed": 1.5}]
        self.state = "idle"  # idle, listening, processing, speaking
        self.state_intensity = 0

    def update(self, delta_time: float = 0.05) -> None:
        """Update animation state."""
        self.rotation = (self.rotation + 2) % 360
        self.pulse = (self.pulse + 0.1) % (2 * math.pi)

        for ring in self.energy_rings:
            ring["angle"] = (ring["angle"] + ring["speed"]) % 360

        if self.state != "idle":
            self.state_intensity = min(1.0, self.state_intensity + 0.05)
        else:
            self.state_intensity = max(0.0, self.state_intensity - 0.05)

    def set_state(self, state: str) -> None:
        """Set hologram state: idle, listening, processing, speaking."""
        self.state = state

    def draw(self) -> None:
        """Render the holographic core."""
        self.canvas.delete("hologram")

        # Draw outer glow aura
        self._draw_aura()

        # Draw energy rings
        self._draw_energy_rings()

        # Draw central core sphere
        self._draw_core_sphere()

        # Draw orbital particles
        self._draw_orbital_particles()

        # Draw state-specific effects
        if self.state == "listening":
            self._draw_listening_effect()
        elif self.state == "processing":
            self._draw_processing_effect()
        elif self.state == "speaking":
            self._draw_speaking_effect()

    def _draw_aura(self) -> None:
        """Draw the outer glowing aura."""
        colors = ["#0099ff", "#00ccff", "#00ffff"]
        for i, color in enumerate(colors):
            offset = 5 + i * 8
            alpha = int(100 - i * 35)
            self.canvas.create_oval(
                self.center_x - (self.radius + offset),
                self.center_y - (self.radius + offset),
                self.center_x + (self.radius + offset),
                self.center_y + (self.radius + offset),
                outline=color,
                width=1,
                tags="hologram",
            )

    def _draw_energy_rings(self) -> None:
        """Draw rotating energy rings."""
        for ring_idx, ring in enumerate(self.energy_rings):
            segments = 12
            ring_radius = self.radius + 30 + ring_idx * 20
            color = ["#00ff99", "#00ffcc", "#00ccff"][ring_idx % 3]

            for i in range(segments):
                angle1 = ring["angle"] + (i * 360 / segments)
                angle2 = ring["angle"] + ((i + 1) * 360 / segments)

                x1 = self.center_x + ring_radius * math.cos(math.radians(angle1))
                y1 = self.center_y + ring_radius * math.sin(math.radians(angle1))
                x2 = self.center_x + ring_radius * math.cos(math.radians(angle2))
                y2 = self.center_y + ring_radius * math.sin(math.radians(angle2))

                brightness = int(255 * (0.5 + 0.5 * math.cos(math.radians(angle1 - ring["angle"]))))
                self.canvas.create_line(x1, y1, x2, y2, fill=color, width=2, tags="hologram")

    def _draw_core_sphere(self) -> None:
        """Draw the central holographic sphere."""
        pulse_amount = 5 * math.sin(self.pulse)
        current_radius = self.radius + pulse_amount

        # Inner glow
        self.canvas.create_oval(
            self.center_x - current_radius,
            self.center_y - current_radius,
            self.center_x + current_radius,
            self.center_y + current_radius,
            fill="#0066ff",
            outline="#00ffff",
            width=2,
            tags="hologram",
        )

        # Bright center
        bright_radius = current_radius * 0.4
        self.canvas.create_oval(
            self.center_x - bright_radius,
            self.center_y - bright_radius,
            self.center_x + bright_radius,
            self.center_y + bright_radius,
            fill="#00ffff",
            outline="#ffffff",
            width=1,
            tags="hologram",
        )

        # Rotating crosshairs
        cross_len = self.radius * 1.4
        angle = math.radians(self.rotation)
        x1 = self.center_x + cross_len * math.cos(angle)
        y1 = self.center_y + cross_len * math.sin(angle)
        x2 = self.center_x - cross_len * math.cos(angle)
        y2 = self.center_y - cross_len * math.sin(angle)
        self.canvas.create_line(x2, y2, x1, y1, fill="#00ccff", width=1, tags="hologram")

        x1 = self.center_x + cross_len * math.cos(angle + math.pi / 2)
        y1 = self.center_y + cross_len * math.sin(angle + math.pi / 2)
        x2 = self.center_x - cross_len * math.cos(angle + math.pi / 2)
        y2 = self.center_y - cross_len * math.sin(angle + math.pi / 2)
        self.canvas.create_line(x2, y2, x1, y1, fill="#00ccff", width=1, tags="hologram")

    def _draw_orbital_particles(self) -> None:
        """Draw particles orbiting the core."""
        num_particles = 16
        for i in range(num_particles):
            angle = (self.rotation + i * 360 / num_particles) % 360
            dist = self.radius + 50
            x = self.center_x + dist * math.cos(math.radians(angle))
            y = self.center_y + dist * math.sin(math.radians(angle))

            size = 2
            self.canvas.create_oval(x - size, y - size, x + size, y + size, fill="#00ffff", outline="#00ffff", tags="hologram")

    def _draw_listening_effect(self) -> None:
        """Draw listening state effect."""
        wave_radius = self.radius + 60
        waves = 3
        for w in range(waves):
            wave_r = wave_radius + w * 15 - (self.rotation % 360) * 0.2
            if wave_r > self.radius + 20:
                alpha = max(0, 150 - w * 50)
                self.canvas.create_oval(
                    self.center_x - wave_r,
                    self.center_y - wave_r,
                    self.center_x + wave_r,
                    self.center_y + wave_r,
                    outline="#00ff99",
                    width=2,
                    tags="hologram",
                )

    def _draw_processing_effect(self) -> None:
        """Draw processing state effect."""
        num_arcs = 4
        for i in range(num_arcs):
            angle = (self.rotation + i * 90) % 360
            angle_width = 30
            start_angle = angle
            end_angle = angle + angle_width

            arc_radius = self.radius + 40
            self._draw_arc(self.center_x, self.center_y, arc_radius, start_angle, end_angle, "#ff6600", 3)

    def _draw_speaking_effect(self) -> None:
        """Draw speaking state effect with sound wave pulses."""
        pulse_count = 4
        for p in range(pulse_count):
            pulse_r = (self.pulse * 40 + p * 15) % 100 + self.radius
            alpha = max(0, 200 - pulse_r * 2)
            self.canvas.create_oval(
                self.center_x - pulse_r,
                self.center_y - pulse_r,
                self.center_x + pulse_r,
                self.center_y + pulse_r,
                outline="#00ffff",
                width=2,
                tags="hologram",
            )

    def _draw_arc(self, cx: int, cy: int, radius: int, start_angle: float, end_angle: float, color: str, width: int) -> None:
        """Draw an arc on the canvas."""
        points = []
        steps = 30
        for step in range(steps + 1):
            angle = start_angle + (end_angle - start_angle) * step / steps
            x = cx + radius * math.cos(math.radians(angle))
            y = cy + radius * math.sin(math.radians(angle))
            points.append((x, y))

        if len(points) > 1:
            for i in range(len(points) - 1):
                self.canvas.create_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], fill=color, width=width, tags="hologram")
