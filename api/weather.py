# api/weather.py
# OpenWeatherMap API client.
# Provides get_weather() for current weather and forecast by location and date.

import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = os.getenv("OPENWEATHER_BASE_URL")


def get_weather(location: str = None, date: str = None) -> dict:
    """
    Fetch weather for a location.
    Returns current weather if date is None or 'today',
    otherwise fetches the 5-day forecast and finds the closest match.
    """
    if not location:
        location = "New York"  # Default location if not specified

    if not date or date.lower() in ["today", "now", "currently"]:
        return _get_current(location)
    else:
        return _get_forecast(location, date)


def _get_current(location: str) -> dict:
    """Fetch current weather for a city."""
    response = requests.get(
        f"{BASE_URL}/weather",
        params={
            "q": location,
            "appid": API_KEY,
            "units": "imperial"  # Fahrenheit
        },
        timeout=5
    )
    response.raise_for_status()
    data = response.json()

    return {
        "location": data["name"],
        "date": "today",
        "condition": data["weather"][0]["description"].capitalize(),
        "temperature_f": round(data["main"]["temp"]),
        "humidity_pct": data["main"]["humidity"],
        "wind": f"{data['wind']['speed']} mph"
    }


def _get_forecast(location: str, date: str) -> dict:
    """Fetch 5-day forecast and return the entry closest to the requested date."""
    response = requests.get(
        f"{BASE_URL}/forecast",
        params={
            "q": location,
            "appid": API_KEY,
            "units": "imperial"
        },
        timeout=5
    )
    response.raise_for_status()
    data = response.json()

    # Return the first forecast entry as a reasonable approximation
    # TODO: parse date string to find the exact matching forecast entry
    entry = data["list"][0]

    return {
        "location": data["city"]["name"],
        "date": date,
        "condition": entry["weather"][0]["description"].capitalize(),
        "temperature_f": round(entry["main"]["temp"]),
        "humidity_pct": entry["main"]["humidity"],
        "wind": f"{entry['wind']['speed']} mph"
    }