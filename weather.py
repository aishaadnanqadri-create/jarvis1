"""Weather lookup utilities for the JARVIS assistant."""

import logging
import requests
from typing import Dict, Optional

from config import WEATHER_API_URL, DEFAULT_SETTINGS

logger = logging.getLogger(__name__)


def fetch_weather(latitude: float, longitude: float) -> Optional[Dict[str, object]]:
    """Fetch weather data from the Open-Meteo API."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,weathercode",
        "current_weather": True,
        "timezone": "auto",
    }
    try:
        response = requests.get(WEATHER_API_URL, params=params, timeout=10)
        response.raise_for_status()
        logger.info("Fetched weather for lat=%s lon=%s", latitude, longitude)
        return response.json()
    except requests.RequestException as error:
        logger.exception("Weather API request failed")
        return None


def format_weather(data: Optional[Dict[str, object]]) -> str:
    """Convert weather API data into a spoken-friendly summary."""
    if not data:
        return "I am unable to retrieve the weather at this time."

    current = data.get("current_weather", {})
    temperature = current.get("temperature")
    windspeed = current.get("windspeed")
    weathercode = current.get("weathercode")
    if temperature is None:
        return "Weather service returned incomplete data."

    condition = "clear skies"
    if weathercode in {1, 2, 3}:
        condition = "partly cloudy skies"
    elif weathercode in {45, 48}:
        condition = "foggy conditions"
    elif weathercode in {51, 53, 55, 61, 63, 65, 80, 81, 82}:
        condition = "rainy weather"
    elif weathercode in {71, 73, 75, 77, 85, 86}:
        condition = "snowy weather"

    logger.info("Formatted weather summary: %s", condition)
    return (
        f"The current temperature is {temperature:.1f} degrees Celsius with {condition} "
        f"and wind speed of {windspeed:.1f} kilometers per hour."
    )
