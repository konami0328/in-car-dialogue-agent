# dm/registry.py
# Maps intent names to their domain dialog manager.
# orchestrator.py calls DMRegistry.get(intent) to dispatch.

from dm.weather_dm import WeatherDM

_REGISTRY = {
    "GetWeather": WeatherDM(),
}


class DMRegistry:

    @staticmethod
    def get(intent: str):
        """
        Return the DM instance for a given intent.
        Returns None if the intent has no registered DM.
        """
        return _REGISTRY.get(intent)