# core/orchestrator.py
# Main request pipeline. Wires NLU, DM, and context together.
# Each stage is a placeholder-friendly stub — swap implementations without changing this file.
#
# Current pipeline (walking skeleton):
#   query → LLM function calling → DM → result
#
# Future pipeline:
#   query → rewrite → arbitration → LLM function calling → DM → NLG → result

from api.llm import function_call, generate
from nlu.tools.registry import get_tools
from dm.registry import DMRegistry
from core.context import context


def handle(query: str, session_id: str) -> dict:
    """
    Process a single user query end-to-end.
    Returns a response dict with at minimum a 'message' key.
    """

    # Stage 1: Query rewrite (stub — returns query as-is for now)
    rewritten = _rewrite(query, session_id)

    # Stage 2: LLM function calling — extract intent and slots
    tools = get_tools(rewritten)
    nlu_result = function_call(rewritten, tools)

    if nlu_result is None:
        return _fallback()

    intent = nlu_result["name"]
    slots = nlu_result["arguments"]

    # Stage 3: Arbitration (stub — always routes to task for now)
    route = _arbitrate(intent)

    if route == "reject":
        return _fallback()

    if route == "chat":
        # TODO: wire to chat module
        return {"message": "I'm not sure how to help with that yet."}

    # Stage 4: Dialog management
    dm = DMRegistry.get(intent)
    if dm is None:
        return _fallback()

    dm_result = dm.handle(intent, slots)

    # Stage 5: Save turn to context
    context.append_turn(session_id, "user", query)
    context.append_turn(session_id, "assistant", str(dm_result.get("data", "")))

    # Stage 6: NLG — generate natural language response
    return _format_response(query, dm_result)


def _rewrite(query: str, session_id: str) -> str:
    """Placeholder for query rewriting using conversation history."""
    # TODO: use context.get_history(session_id) + LLM to resolve coreferences
    return query


def _arbitrate(intent: str) -> str:
    """
    Placeholder for intent arbitration.
    Returns 'task', 'chat', or 'reject'.
    """
    # TODO: replace with LLM-based arbitration
    if intent == "Unknown":
        return "reject"
    return "task"


def _format_response(query: str, dm_result: dict) -> dict:
    """Generate a natural language response from DM result using NLG."""
    if dm_result["type"] == "clarification":
        return {"message": dm_result["message"]}
    nlg_response = generate(query, dm_result["data"])
    return {"message": nlg_response}


def _fallback() -> dict:
    """Default response when nothing matches."""
    return {"message": "Sorry, I didn't understand that. Could you rephrase?"}