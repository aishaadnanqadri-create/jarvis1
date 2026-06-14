"""Command parsing and execution for JARVIS."""

import logging
from typing import Optional

from ai_chat import chat
from config import APPLICATION_SHORTCUTS, WEBSITE_SHORTCUTS, DEFAULT_WAKE_WORD
from knowledge import answer_knowledge_query
from system_tools import (
    get_battery_status,
    get_cpu_usage,
    get_ram_usage,
    get_time_date,
    open_application,
    open_search,
    open_website,
)
from weather import fetch_weather, format_weather

logger = logging.getLogger(__name__)


def execute_command(command: str) -> str:
    """Map a user command to an assistant action and return a response."""
    command = command.strip().lower()
    logger.info("Executing command: %s", command)

    try:
        if not command:
            return "Please say or enter a command."

        if "open notepad" in command:
            return open_application(APPLICATION_SHORTCUTS["notepad"])
        if "calculator" in command or "open calc" in command:
            return open_application(APPLICATION_SHORTCUTS["calculator"])
        if "paint" in command:
            return open_application(APPLICATION_SHORTCUTS["paint"])
        if "vscode" in command or "visual studio code" in command:
            return open_application(APPLICATION_SHORTCUTS["vscode"])
        if "chrome" in command or "google chrome" in command:
            return open_application(APPLICATION_SHORTCUTS["chrome"])

        if "open google" in command or command == "google":
            return open_website(WEBSITE_SHORTCUTS["google"])
        if "youtube" in command:
            return open_website(WEBSITE_SHORTCUTS["youtube"])
        if "facebook" in command:
            return open_website(WEBSITE_SHORTCUTS["facebook"])
        if "instagram" in command:
            return open_website(WEBSITE_SHORTCUTS["instagram"])
        if "chatgpt" in command or "open chatgpt" in command:
            return open_website(WEBSITE_SHORTCUTS["chatgpt"])

        if "time" in command or "date" in command:
            return get_time_date()

        if "weather" in command:
            from config import DEFAULT_SETTINGS

            location = DEFAULT_SETTINGS.get("location", {})
            weather_data = fetch_weather(latitude=location["latitude"], longitude=location["longitude"])
            return format_weather(weather_data)

        if "cpu" in command or "system information" in command:
            return get_cpu_usage()
        if "ram" in command or "memory usage" in command:
            return get_ram_usage()
        if "battery" in command or "power" in command:
            return get_battery_status()

        if "chat mode" in command or "ai chat" in command:
            return chat(command)

        knowledge_response = answer_knowledge_query(command)
        if knowledge_response:
            if knowledge_response.startswith("I am searching my world knowledge base"):
                return open_search(command)
            return knowledge_response

        if command.startswith(DEFAULT_WAKE_WORD):
            cleaned = command.replace(DEFAULT_WAKE_WORD, "", 1).strip()
            if cleaned:
                return execute_command(cleaned)
            return "Yes sir? I am listening."

        return chat(command)
    except Exception as error:
        logger.exception("Error while executing command")
        return f"I encountered an error while processing that command: {error}"
