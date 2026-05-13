# nlu/tools/weather.py
# Tool definitions for the weather domain.
# Used by the LLM for function calling to extract intent and slots.

WEATHER_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "GetWeather",
            "description": (
                "Query the weather for a location and time. "
                "Returns current weather if no date is specified, "
                "or forecast if a future date is given. "
                "Do not match if the user is asking about air quality or road conditions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City or area name. Leave empty if not specified."
                    },
                    "date": {
                        "type": "string",
                        "description": (
                            "Time expression such as today, tomorrow, this weekend, next Monday. "
                            "Leave empty for current weather."
                        )
                    }
                },
                "required": []
            }
        }
    }
]