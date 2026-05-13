# nlu/tools/registry.py
# Central registry for all tool definitions.
# Returns the full tool list for LLM function calling.
# In later stages, get_tools() will accept a query and filter by domain
# using BERT intent recall — callers never need to change.

from nlu.tools.weather import WEATHER_TOOLS

# Map each domain to its tool list
_REGISTRY = {
    "weather": WEATHER_TOOLS,
}

# Fallback tool — always included so LLM has an exit when nothing matches
_FALLBACK_TOOL = [
    {
        "type": "function",
        "function": {
            "name": "Unknown",
            "description": (
                "Use this when the user input does not match any available skill. "
                "Do not use if any other tool is a reasonable match."
            ),
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    }
]


def get_tools(query: str = None) -> list:
    """
    Return the tool list to pass to the LLM.

    Walking skeleton: returns all registered tools regardless of query.
    Future: pass query to BERT intent recall and filter by domain.
    """
    tools = []
    for domain_tools in _REGISTRY.values():
        tools.extend(domain_tools)
    tools.extend(_FALLBACK_TOOL)
    return tools


def get_tools_by_domain(domains: list) -> list:
    """Return tools for specific domains only. Used after BERT intent recall."""
    tools = []
    for domain in domains:
        tools.extend(_REGISTRY.get(domain, []))
    tools.extend(_FALLBACK_TOOL)
    return tools