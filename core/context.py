# core/context.py
# Manages per-user conversation history using Redis.
# Provides get, append, and clear operations with automatic TTL expiry.

import redis
import json


TTL = 40  # Seconds before a session is considered expired


class RedisContext:

    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.client = redis.Redis(
            host=host,
            port=port,
            db=db,
            decode_responses=True
        )
        self.ttl = TTL

    def _key(self, session_id: str) -> str:
        return f"voice:history:{session_id}"

    def get_history(self, session_id: str) -> list:
        """Return conversation history for a session. Returns [] if not found or expired."""
        data = self.client.get(self._key(session_id))
        return json.loads(data) if data else []

    def save_history(self, session_id: str, history: list):
        """Overwrite the full history for a session and reset TTL."""
        self.client.set(
            self._key(session_id),
            json.dumps(history, ensure_ascii=False),
            ex=self.ttl
        )

    def append_turn(self, session_id: str, role: str, content: str):
        """Append a single turn to the session history."""
        history = self.get_history(session_id)
        history.append({"role": role, "content": content})
        self.save_history(session_id, history)

    def clear_history(self, session_id: str):
        """Delete the history for a session."""
        self.client.delete(self._key(session_id))


# Global singleton — shared across all modules
context = RedisContext()