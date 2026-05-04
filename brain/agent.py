import anthropic
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from tools.apps import open_app
from tools.search import web_search
from tools.weather import get_weather
from tools.files import open_recent_file
from tools.datetime_tool import get_datetime

SYSTEM_PROMPT = """You are Jarvis, a concise and helpful voice-activated AI assistant running on macOS.
You respond in short, natural spoken sentences — no markdown, no bullet points, no lists.
When the user asks you to do something, use the appropriate tool and confirm what you did.
If a tool returns an error, tell the user plainly what went wrong.
Keep every response under 3 sentences."""

TOOLS = [
    {
        "name": "open_app",
        "description": "Open a macOS application by name.",
        "input_schema": {
            "type": "object",
            "properties": {
                "app_name": {
                    "type": "string",
                    "description": "Application name, e.g. 'Chrome', 'VS Code', 'Finder'.",
                }
            },
            "required": ["app_name"],
        },
    },
    {
        "name": "web_search",
        "description": "Open a web browser and perform a Google search.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query.",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_weather",
        "description": "Get current weather for a city using the Open-Meteo API (no API key needed).",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City name. Leave empty to use the default location.",
                }
            },
            "required": [],
        },
    },
    {
        "name": "open_recent_file",
        "description": "Open the most recently modified file in a directory.",
        "input_schema": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to search. Defaults to ~/Desktop if empty.",
                }
            },
            "required": [],
        },
    },
    {
        "name": "get_datetime",
        "description": "Get the current date and time.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
]

TOOL_DISPATCH = {
    "open_app": lambda inp: open_app(inp["app_name"]),
    "web_search": lambda inp: web_search(inp["query"]),
    "get_weather": lambda inp: get_weather(inp.get("location", "")),
    "open_recent_file": lambda inp: open_recent_file(inp.get("directory", "")),
    "get_datetime": lambda _: get_datetime(),
}


class JarvisAgent:
    def __init__(self):
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
        self._client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    def process(self, user_text: str) -> str:
        """Send user text to Claude, handle tool calls, return final spoken response."""
        messages = [{"role": "user", "content": user_text}]

        while True:
            response = self._client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=512,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )

            if response.stop_reason == "end_turn":
                return self._extract_text(response)

            if response.stop_reason == "tool_use":
                messages.append({"role": "assistant", "content": response.content})
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        print(f"[brain] Tool call: {block.name}({block.input})")
                        handler = TOOL_DISPATCH.get(block.name)
                        result = handler(block.input) if handler else f"Unknown tool: {block.name}"
                        print(f"[brain] Tool result: {result}")
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        })
                messages.append({"role": "user", "content": tool_results})
            else:
                return self._extract_text(response)

    @staticmethod
    def _extract_text(response) -> str:
        for block in response.content:
            if hasattr(block, "text"):
                return block.text.strip()
        return "I'm not sure how to respond to that."
