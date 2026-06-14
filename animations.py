"""Advanced animation effects and transitions for premium UI."""

import math
import time
import tkinter as tk
from typing import Callable, Dict, List, Optional, Tuple


class EasingFunctions:
    """Collection of easing functions for smooth animations."""

    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        """Quadratic ease-in-out."""
        return t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2

    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        """Cubic ease-in-out."""
        return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2

    @staticmethod
    def ease_out_elastic(t: float) -> float:
        """Elastic ease-out."""
        if t == 0:
            return 0
        if t == 1:
            return 1
        c5 = (2 * math.pi) / 4.5
        return math.pow(2, -10 * t) * math.sin((t * 10 - 0.75) * c5) + 1

    @staticmethod
    def ease_out_bounce(t: float) -> float:
        """Bounce ease-out."""
        n1 = 7.5625
        d1 = 2.75

        if t < 1 / d1:
            return n1 * t * t
        elif t < 2 / d1:
            t -= 1.5 / d1
            return n1 * t * t + 0.75
        elif t < 2.5 / d1:
            t -= 2.25 / d1
            return n1 * t * t + 0.9375
        else:
            t -= 2.625 / d1
            return n1 * t * t + 0.984375


class TransitionEffect:
    """Base class for transition effects."""

    def __init__(self, duration_ms: int = 500, easing: Optional[Callable[[float], float]] = None):
        self.duration_ms = duration_ms
        self.easing = easing or EasingFunctions.ease_in_out_quad
        self.start_time = None
        self.complete = False

    def start(self) -> None:
        """Start the transition."""
        self.start_time = time.time()

    def update(self) -> float:
        """Update and return progress (0.0 to 1.0)."""
        if self.start_time is None:
            return 0.0

        elapsed = (time.time() - self.start_time) * 1000
        if elapsed >= self.duration_ms:
            self.complete = True
            return 1.0

        progress = elapsed / self.duration_ms
        return self.easing(progress)


class FadeEffect(TransitionEffect):
    """Fade in/out effect."""

    def __init__(self, widget: tk.Widget, fade_in: bool = True, duration_ms: int = 500):
        super().__init__(duration_ms)
        self.widget = widget
        self.fade_in = fade_in
        self.original_alpha = widget.winfo_fpixel((0, 0))[0] if hasattr(widget, "winfo_fpixel") else 1.0

    def apply(self, progress: float) -> None:
        """Apply fade effect."""
        if self.fade_in:
            alpha = progress
        else:
            alpha = 1.0 - progress

        try:
            self.widget.attributes("-alpha", alpha)
        except tk.TclError:
            pass


class SlideEffect(TransitionEffect):
    """Slide in/out effect."""

    def __init__(
        self,
        widget: tk.Widget,
        start_x: int,
        start_y: int,
        end_x: int,
        end_y: int,
        duration_ms: int = 500,
        easing: Optional[Callable[[float], float]] = None,
    ):
        super().__init__(duration_ms, easing or EasingFunctions.ease_out_elastic)
        self.widget = widget
        self.start_x = start_x
        self.start_y = start_y
        self.end_x = end_x
        self.end_y = end_y

    def apply(self, progress: float) -> None:
        """Apply slide effect."""
        current_x = self.start_x + (self.end_x - self.start_x) * progress
        current_y = self.start_y + (self.end_y - self.start_y) * progress

        try:
            self.widget.place(x=int(current_x), y=int(current_y))
        except tk.TclError:
            pass


class GlowEffect:
    """Glowing highlight effect for UI elements."""

    def __init__(self, widget: tk.Widget, color: str = "#00ffff", duration_ms: int = 1000):
        self.widget = widget
        self.color = color
        self.duration_ms = duration_ms
        self.frame = 0
        self.max_frames = 60

    def update(self) -> None:
        """Update glow effect."""
        self.frame = (self.frame + 1) % self.max_frames
        intensity = abs(math.sin(self.frame / self.max_frames * math.pi))

        try:
            self.widget.config(highlightthickness=int(2 * intensity))
            self.widget.config(highlightcolor=self.color)
        except tk.TclError:
            pass


class PulseEffect:
    """Pulsing animation effect."""

    def __init__(self, widget: tk.Widget, scale_factor: float = 1.1, duration_ms: int = 1000):
        self.widget = widget
        self.scale_factor = scale_factor
        self.duration_ms = duration_ms
        self.frame = 0
        self.original_width = widget.winfo_width()
        self.original_height = widget.winfo_height()

    def update(self) -> None:
        """Update pulse effect."""
        self.frame = (self.frame + 1) % 60
        scale = 1.0 + (self.scale_factor - 1.0) * abs(math.sin(self.frame / 30 * math.pi))

        try:
            self.widget.config(width=int(self.original_width * scale), height=int(self.original_height * scale))
        except tk.TclError:
            pass


class AnimationManager:
    """Manages multiple animations running simultaneously."""

    def __init__(self, parent_widget: tk.Widget):
        self.parent = parent_widget
        self.animations: Dict[str, TransitionEffect] = {}
        self.effects: List[GlowEffect | PulseEffect] = []
        self.running = False

    def add_transition(self, name: str, transition: TransitionEffect) -> None:
        """Add a transition animation."""
        self.animations[name] = transition
        transition.start()
        if not self.running:
            self.running = True
            self._update()

    def add_effect(self, effect: GlowEffect | PulseEffect) -> None:
        """Add a continuous effect."""
        self.effects.append(effect)
        if not self.running:
            self.running = True
            self._update()

    def remove_transition(self, name: str) -> None:
        """Remove a transition animation."""
        if name in self.animations:
            del self.animations[name]

    def _update(self) -> None:
        """Update all active animations."""
        if not self.running:
            return

        completed = []
        for name, transition in self.animations.items():
            progress = transition.update()
            if isinstance(transition, FadeEffect):
                transition.apply(progress)
            elif isinstance(transition, SlideEffect):
                transition.apply(progress)

            if transition.complete:
                completed.append(name)

        for name in completed:
            self.remove_transition(name)

        for effect in self.effects:
            effect.update()

        if self.animations or self.effects:
            self.parent.after(16, self._update)
        else:
            self.running = False
