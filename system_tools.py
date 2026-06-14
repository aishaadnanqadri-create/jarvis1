"""System utility tools for the JARVIS assistant.

This module provides platform-specific helpers for opening applications,
querying CPU and memory usage, and reading battery state.
"""

import logging
import os
import subprocess
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus

try:
    import psutil
except ImportError:
    psutil = None

logger = logging.getLogger(__name__)


def open_application(name: str) -> str:
    """Open a standard Windows application by name."""
    try:
        if os.name != "nt":
            return "Application launching is supported only on Windows."

        subprocess.Popen(name, shell=True)
        logger.info("Opened application: %s", name)
        return f"Opening {name}."
    except Exception as error:
        logger.exception("Failed to open application %s", name)
        return f"I could not launch {name}. {error}"


def open_website(url: str) -> str:
    """Open the requested website in the default browser."""
    try:
        webbrowser.open(url, new=2)
        logger.info("Opened website: %s", url)
        return f"Opening {url}."
    except Exception as error:
        logger.exception("Failed to open website %s", url)
        return f"I could not open the website. {error}"


def get_cpu_usage() -> str:
    """Return the current CPU utilization percentage."""
    if psutil is None:
        return "CPU usage is unavailable on this platform."

    try:
        cpu_value = psutil.cpu_percent(interval=1)
        logger.info("CPU usage read: %s%%", cpu_value)
        return f"CPU usage is currently {cpu_value:.1f} percent."
    except Exception as error:
        logger.exception("Failed to read CPU usage")
        return "I could not read CPU usage at the moment."


def get_ram_usage() -> str:
    """Return the current RAM usage statistics."""
    if psutil is None:
        return "RAM usage is unavailable on this platform."

    try:
        memory = psutil.virtual_memory()
        used_gb = memory.used / 1024 ** 3
        total_gb = memory.total / 1024 ** 3
        percent = memory.percent
        logger.info("RAM usage read: %s%%", percent)
        return f"RAM usage is {percent:.1f} percent, {used_gb:.1f} GB of {total_gb:.1f} GB used."
    except Exception as error:
        logger.exception("Failed to read RAM usage")
        return "I could not read RAM usage at the moment."


def get_battery_status() -> str:
    """Return the current battery percentage if available."""
    if psutil is None:
        return "Battery status is unavailable on this platform."

    try:
        battery = psutil.sensors_battery()
        if battery is None:
            logger.warning("Battery status unavailable")
            return "Battery information is not available on this system."

        plugged = battery.power_plugged
        percent = battery.percent
        state = "charging" if plugged else "discharging"
        logger.info("Battery status read: %s%% (%s)", percent, state)
        return f"Battery is at {percent:.0f} percent and is currently {state}."
    except Exception as error:
        logger.exception("Failed to read battery status")
        return "I could not read battery status at the moment."


def open_search(query: str) -> str:
    """Open a browser search for a general question when the assistant needs more context."""
    try:
        search_url = f"https://www.google.com/search?q={quote_plus(query)}"
        webbrowser.open(search_url, new=2)
        logger.info("Opened online search for: %s", query)
        return "I could not find a precise answer in my knowledge database, so I opened a search for you in the browser."
    except Exception as error:
        logger.exception("Failed to open web search")
        return f"I could not open a browser search. {error}"


def get_time_date() -> str:
    """Return a friendly time and date string."""
    now = datetime.now()
    spoken = now.strftime("%A, %B %d, %Y at %I:%M %p")
    logger.info("Time and date requested: %s", spoken)
    return f"The current date and time is {spoken}."
