# api/llm.py
# DeepSeek LLM client.
# Provides two functions:
#   function_call() — intent and slot extraction via function calling
#   generate()      — natural language response generation (NLG)

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

_client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
)

MODEL = "deepseek-chat"

_NLU_SYSTEM_PROMPT = (
    "You are a car voice assistant. "
    "Match the user input to the most appropriate function. "
    "If nothing matches, use Unknown."
)

_NLG_SYSTEM_PROMPT = (
    "You are a car voice assistant. "
    "Generate a concise, natural spoken response based on the user's query and the tool result. "
    "Keep it under 2 sentences. Do not repeat the question. Do not use markdown."
)


def function_call(query: str, tools: list) -> dict | None:
    """
    Send a query to DeepSeek with a list of tools.
    Returns the first tool call result as a dict:
        {"name": "GetWeather", "arguments": {"location": "Seattle", "date": "tomorrow"}}
    Returns None if no tool was called.
    """
    response = _client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": _NLU_SYSTEM_PROMPT},
            {"role": "user", "content": query}
        ],
        tools=tools,
        tool_choice="auto",
        temperature=0,
    )

    message = response.choices[0].message

    if not message.tool_calls:
        return None

    tool_call = message.tool_calls[0]

    return {
        "name": tool_call.function.name,
        "arguments": json.loads(tool_call.function.arguments)
    }


def generate(query: str, tool_result: dict) -> str:
    """
    Generate a natural language response from a tool result.
    Returns a plain text string suitable for text-to-speech.
    """
    response = _client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": _NLG_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"User query: {query}\nTool result: {tool_result}"
            }
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content.strip()