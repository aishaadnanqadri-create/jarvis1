"""Entry point for the JARVIS desktop assistant or Android app."""

import logging
import sys
from pathlib import Path

from assistant import JarvisAssistant
from config import IS_ANDROID, LOG_FILE, get_build_info
from gui_premium import PremiumJarvisGUI
from installer import create_shortcut
from single_instance import acquire_instance_lock, release_instance_lock
from startup_sequence import StartupSequence


def log_build_info() -> None:
    """Log build metadata at application startup."""
    build_info = get_build_info()
    logger = logging.getLogger(__name__)
    logger.info("Launching %s version %s", build_info["source_path"], build_info["version"])
    logger.info("Build date: %s", build_info["build_date"])
    logger.info("Executable mode: %s", build_info["frozen"])
    logger.info("Application root: %s", build_info["application_root"])


def configure_logging() -> None:
    """Set up logging to a file and the console."""
    handlers = [
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ]
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=handlers,
    )


def main() -> None:
    """Start the JARVIS assistant application with premium UI and startup sequence."""
    if IS_ANDROID:
        from mobile.main import JarvisMobileApp

        JarvisMobileApp().run()
        return

    configure_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting JARVIS application")

    lock_handle = acquire_instance_lock()
    if lock_handle is None:
        logger.warning("Another JARVIS instance is already running. Exiting.")
        return

    try:
        assistant = JarvisAssistant()

        # Create main GUI window
        gui = PremiumJarvisGUI(assistant)

        log_build_info()

        # Show startup sequence
        startup = StartupSequence(gui)
        startup.start()

        # Wait for startup to complete before showing GUI
        gui.after(500, lambda: gui.deiconify() if not gui.state() == "normal" else None)

        if getattr(sys, "frozen", False):
            exe_path = Path(sys.executable)
            try:
                create_shortcut(exe_path)
            except Exception as error:
                logger.exception("Failed creating desktop shortcut: %s", error)

        gui.mainloop()
    finally:
        release_instance_lock(lock_handle)


if __name__ == "__main__":
    main()
