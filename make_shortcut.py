"""Create a desktop shortcut for the built JARVIS executable."""

import logging
import os
from pathlib import Path

from config import ICON_FILE

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def get_desktop_path() -> Path:
    """Return the current user's desktop folder."""
    return Path(os.path.join(os.path.expanduser("~"), "Desktop"))


def create_shortcut(exe_path: Path, icon_path: Path) -> None:
    """Create a Windows shortcut to the executable using the custom icon."""
    try:
        import pythoncom
        from win32com.shell import shell
    except ImportError as error:
        logger.error("pywin32 is required to create shortcuts: %s", error)
        return

    desktop = get_desktop_path()
    shortcut_path = desktop / "JARVIS.lnk"
    shell_link = pythoncom.CoCreateInstance(
        shell.CLSID_ShellLink,
        None,
        pythoncom.CLSCTX_INPROC_SERVER,
        shell.IID_IShellLink,
    )
    shell_link.SetPath(str(exe_path))
    shell_link.SetArguments("")
    shell_link.SetWorkingDirectory(str(exe_path.parent))
    shell_link.SetDescription("Launch JARVIS Desktop Assistant")
    shell_link.SetIconLocation(str(icon_path), 0)
    persist_file = shell_link.QueryInterface(pythoncom.IID_IPersistFile)
    persist_file.Save(str(shortcut_path), 0)
    logger.info("Desktop shortcut created at %s", shortcut_path)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent
    legacy_exe = project_root / "dist" / "JARVIS.exe"
    folder_exe = project_root / "dist" / "JARVIS" / "JARVIS.exe"
    if folder_exe.exists():
        exe_path = folder_exe
    else:
        exe_path = legacy_exe

    icon_path = project_root / "assets" / "jarvis_icon.ico"
    if exe_path.exists() and icon_path.exists():
        logger.info("Creating shortcut for executable: %s", exe_path)
        create_shortcut(exe_path, icon_path)
    else:
        logger.error("Expected executable or icon missing: %s, %s", exe_path, icon_path)
