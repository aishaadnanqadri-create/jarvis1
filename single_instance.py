import msvcrt
from pathlib import Path
from typing import Optional

from config import BASE_DIR

LOCK_FILE = BASE_DIR / "jarvis_single_instance.lock"


def acquire_instance_lock() -> Optional[object]:
    """Acquire a file lock to prevent multiple JARVIS instances."""
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        lock_handle = open(LOCK_FILE, "a+b")
        msvcrt.locking(lock_handle.fileno(), msvcrt.LK_NBLCK, 1)
        return lock_handle
    except OSError:
        return None


def release_instance_lock(lock_handle: Optional[object]) -> None:
    """Release the file lock when the application exits."""
    if lock_handle is None:
        return
    try:
        lock_handle.seek(0)
        msvcrt.locking(lock_handle.fileno(), msvcrt.LK_UNLCK, 1)
        lock_handle.close()
    except OSError:
        pass
