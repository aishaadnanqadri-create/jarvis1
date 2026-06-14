"""Conversation memory management for JARVIS."""

import json
import logging
from pathlib import Path
from typing import List

from config import MEMORY_FILE, DEFAULT_SETTINGS

logger = logging.getLogger(__name__)


def initialize_memory_file() -> None:
    """Create the memory file if it does not exist."""
    if not MEMORY_FILE.exists():
        MEMORY_FILE.write_text(json.dumps({"conversations": []}, indent=4), encoding="utf-8")
        logger.info("Created new memory file at %s", MEMORY_FILE)


def load_conversations() -> List[dict]:
    """Load the persisted conversation memory from disk."""
    initialize_memory_file()
    with MEMORY_FILE.open("r", encoding="utf-8") as memory_file:
        data = json.load(memory_file)
    return data.get("conversations", [])


def save_conversation_entry(user_text: str, assistant_text: str) -> None:
    """Append a conversation exchange to the memory file."""
    conversations = load_conversations()
    conversations.append({"user": user_text, "assistant": assistant_text})
    with MEMORY_FILE.open("w", encoding="utf-8") as memory_file:
        json.dump({"conversations": conversations}, memory_file, indent=4)
    logger.info("Saved conversation entry: %s", user_text)


def get_memory_summary(limit: int = 10) -> List[dict]:
    """Return a shallow history of recent conversation exchanges."""
    conversations = load_conversations()
    return conversations[-limit:]
