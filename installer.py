"""Installer helper for JARVIS to create desktop shortcut and startup task."""

import logging
import os
import sys
from pathlib import Path

from config import APP_NAME, ICON_FILE

logger = logging.getLogger(__name__)


def get_desktop_path() -> Path:
    """Get the current user's desktop path."""
    try:
        import pythoncom
        from win32com.shell import shell, shellcon

        desktop_path = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    except Exception:
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

    desktop = Path(desktop_path)
    desktop.mkdir(parents=True, exist_ok=True)
    return desktop


def get_startup_path() -> Path:
    """Get the current user's Windows startup folder path."""
    startup_path = os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
    return Path(startup_path)


def create_shortcut(exe_path: Path) -> None:
    """Create a desktop shortcut for JARVIS using the custom icon."""
    desktop = get_desktop_path()
    if not exe_path.exists():
        logger.error("Cannot create desktop shortcut because executable does not exist: %s", exe_path)
        return

    if not desktop.exists():
        logger.error("Cannot create desktop shortcut because desktop path does not exist: %s", desktop)
        return

    if not exe_path.parent.exists():
        logger.warning("Executable parent directory does not exist, using desktop as working directory: %s", exe_path.parent)

    shortcut_path = desktop / "JARVIS.lnk"
    try:
        import pythoncom
        from win32com.shell import shell, shellcon
    except ImportError as error:
        logger.error("pywin32 is required to create shortcuts: %s", error)
        return

    logger.info(
        "Creating desktop shortcut: exe=%s, shortcut=%s, desktop=%s, icon=%s, working_dir=%s",
        exe_path,
        shortcut_path,
        desktop,
        ICON_FILE if ICON_FILE.exists() else exe_path,
        exe_path.parent if exe_path.parent.exists() else desktop,
    )

    try:
        shell_link = pythoncom.CoCreateInstance(
            shell.CLSID_ShellLink,
            None,
            pythoncom.CLSCTX_INPROC_SERVER,
            shell.IID_IShellLink,
        )
        shell_link.SetPath(str(exe_path))
        shell_link.SetArguments("")
        shell_link.SetWorkingDirectory(str(exe_path.parent if exe_path.parent.exists() else desktop))
        shell_link.SetDescription(f"Start {APP_NAME} AI Assistant")

        if ICON_FILE.exists():
            shell_link.SetIconLocation(str(ICON_FILE), 0)
        else:
            logger.warning("Icon file missing at %s. Using executable icon instead.", ICON_FILE)
            shell_link.SetIconLocation(str(exe_path), 0)

        persist_file = shell_link.QueryInterface(pythoncom.IID_IPersistFile)
        persist_file.Save(str(shortcut_path), 0)
        logger.info("Created desktop shortcut at %s", shortcut_path)
    except Exception as error:
        logger.exception(
            "Failed to create desktop shortcut. exe_path=%s, shortcut_path=%s, desktop=%s, icon=%s, working_dir=%s: %s",
            exe_path,
            shortcut_path,
            desktop,
            ICON_FILE,
            exe_path.parent if exe_path.parent.exists() else desktop,
            error,
        )


def enable_startup(exe_path: Path) -> None:
    """Create a startup shortcut to launch JARVIS at Windows login."""
    startup_folder = get_startup_path()
    startup_folder.mkdir(parents=True, exist_ok=True)
    shortcut_path = startup_folder / "JARVIS.lnk"
    try:
        import pythoncom
        from win32com.shell import shell, shellcon
    except ImportError as error:
        logger.error("pywin32 is required to create startup shortcuts: %s", error)
        return

    try:
        shell_link = pythoncom.CoCreateInstance(
            shell.CLSID_ShellLink,
            None,
            pythoncom.CLSCTX_INPROC_SERVER,
            shell.IID_IShellLink,
        )
        shell_link.SetPath(str(exe_path))
        shell_link.SetArguments("")
        shell_link.SetWorkingDirectory(str(exe_path.parent))
        shell_link.SetDescription(f"Start {APP_NAME} on Windows startup")

        if ICON_FILE.exists():
            shell_link.SetIconLocation(str(ICON_FILE), 0)
        else:
            logger.warning("Icon file missing at %s while enabling startup. Using executable icon instead.", ICON_FILE)
            shell_link.SetIconLocation(str(exe_path), 0)

        persist_file = shell_link.QueryInterface(pythoncom.IID_IPersistFile)
        persist_file.Save(str(shortcut_path), 0)
        logger.info("Enabled Windows startup launch at %s", shortcut_path)
    except Exception as error:
        logger.exception(
            "Failed to enable startup shortcut. exe_path=%s, shortcut_path=%s, startup_folder=%s, icon=%s: %s",
            exe_path,
            shortcut_path,
            startup_folder,
            ICON_FILE,
            error,
        )


def disable_startup() -> None:
    """Remove the JARVIS startup shortcut if it exists."""
    startup_folder = get_startup_path()
    shortcut_path = startup_folder / "JARVIS.lnk"
    if shortcut_path.exists():
        try:
            shortcut_path.unlink()
            logger.info("Removed JARVIS startup shortcut at %s", shortcut_path)
        except OSError as error:
            logger.error("Could not remove startup shortcut: %s", error)


def install(exe_path: Path, startup: bool = False) -> None:
    """Install JARVIS by creating a desktop shortcut and optional startup entry."""
    create_shortcut(exe_path)
    if startup:
        enable_startup(exe_path)
