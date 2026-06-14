import logging
import os
import sys
import threading
from pathlib import Path

try:
    import pystray
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    pystray = None

logger = logging.getLogger(__name__)


def _create_icon_image(size: int = 64) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((4, 4, size - 4, size - 4), fill=(0, 204, 255, 255), outline=(0, 255, 255, 255), width=4)
    draw.ellipse((size * 0.25, size * 0.25, size * 0.75, size * 0.75), fill=(0, 128, 255, 180))
    return image


class TrayIcon:
    def __init__(self, gui, startup_callback):
        self.gui = gui
        self.startup_callback = startup_callback
        self.icon = None
        self.thread = None
        self.running = False

    def _open(self, icon, item):
        self.gui.show_window()

    def _hide(self, icon, item):
        self.gui.hide_window()

    def _restart(self, icon, item):
        self.startup_callback(restart=True)

    def _exit(self, icon, item):
        self.running = False
        try:
            if hasattr(self.gui, "on_closing"):
                self.gui.on_closing()
        except Exception:
            pass
        try:
            icon.stop()
        except Exception:
            pass
        try:
            self.gui.quit()
        except Exception:
            pass

    def run(self):
        if pystray is None:
            logger.warning("pystray not installed; tray icon disabled")
            return

        image = _create_icon_image()
        menu = pystray.Menu(
            pystray.MenuItem("Open JARVIS", self._open),
            pystray.MenuItem("Hide JARVIS", self._hide),
            pystray.MenuItem("Restart JARVIS", self._restart),
            pystray.MenuItem("Exit JARVIS", self._exit),
        )

        self.icon = pystray.Icon("JarvisTray", image, "JARVIS", menu)
        self.running = True
        self.icon.run()

    def start(self):
        if self.thread is None:
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()
