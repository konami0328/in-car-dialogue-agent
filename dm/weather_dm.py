# dm/weather_dm.py
# Dialog manager for the weather domain.
# Validates slots, calls the OpenWeatherMap API, and returns the result.

from dm.base import BaseDM
from api.weather import get_weather


class WeatherDM(BaseDM):

    required_slots = {
        "GetWeather": []  # location and date are both optional
    }

    slot_mapping = {
        "location": "location",
        "date": "date"
    }

    def execute(self, intent: str, slots: dict) -> dict:
        """Call the weather API and return the result."""
        return get_weather(
            location=slots.get("location"),
            date=slots.get("date")
        )