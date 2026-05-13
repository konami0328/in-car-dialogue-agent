# dm/base.py
# Abstract base class for all domain dialog managers.
# Defines the fixed pipeline: validate slots → map slots → execute → return result.
# Subclasses only need to define required_slots, slot_mapping, and execute().

from abc import ABC, abstractmethod


class BaseDM(ABC):

    # Define which slots are required per intent
    # e.g. {"SetTemperature": ["value"], "GetWeather": []}
    required_slots: dict = {}

    # Map LLM-extracted slot names to tool/API parameter names
    # e.g. {"location": "city"}
    slot_mapping: dict = {}

    def handle(self, intent: str, slots: dict) -> dict:
        """
        Main entry point. Runs the full DM pipeline.
        Returns either a clarification request or the tool result.
        """
        # 1. Check required slots
        missing = self._check_slots(intent, slots)
        if missing:
            return self._ask_for_slot(missing[0])

        # 2. Map slot names
        mapped_slots = self._map_slots(slots)

        # 3. Execute tool call (subclass implements this)
        result = self.execute(intent, mapped_slots)

        return {"type": "result", "data": result}

    @abstractmethod
    def execute(self, intent: str, slots: dict) -> dict:
        """Call the actual tool or API. Must be implemented by subclass."""
        raise NotImplementedError

    def _check_slots(self, intent: str, slots: dict) -> list:
        """Return list of missing required slot names."""
        required = self.required_slots.get(intent, [])
        return [s for s in required if not slots.get(s)]

    def _map_slots(self, slots: dict) -> dict:
        """Rename slot keys according to slot_mapping."""
        return {
            self.slot_mapping.get(k, k): v
            for k, v in slots.items()
            if v  # skip empty values
        }

    def _ask_for_slot(self, slot_name: str) -> dict:
        """Return a clarification response asking for a missing slot."""
        prompts = {
            "value": "What value would you like to set?",
            "date": "Which date are you asking about?",
            "location": "Which location are you asking about?",
            "position": "Which seat or zone are you referring to?",
        }
        message = prompts.get(slot_name, f"Could you provide the {slot_name}?")
        return {"type": "clarification", "message": message}