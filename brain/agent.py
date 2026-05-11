from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL
from tools.apps import open_app
from tools.search import web_search
from tools.weather import get_weather
from tools.files import open_recent_file
from tools.datetime_tool import get_datetime
from tools.spotify import spotify_control
from tools.imessage import send_imessage
from tools.volume import set_volume
from tools.timer import set_timer, cancel_timer, list_timers
from tools.moodle import get_assignments, get_schedule, read_course_outlines

SYSTEM_PROMPT = """You are Jarvis, a concise and helpful voice-activated AI assistant running on macOS.
Always respond in English only, regardless of the language the user speaks.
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
    {
        "name": "spotify_control",
        "description": "Control Spotify: play, pause, next track, previous track, or play a specific song/artist.",
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Action to perform: 'play', 'pause', 'next', 'previous'.",
                },
                "query": {
                    "type": "string",
                    "description": "Song or artist name to search and play. Only used when action is 'play'.",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "send_imessage",
        "description": "Send an iMessage or SMS to a contact by name or phone number.",
        "input_schema": {
            "type": "object",
            "properties": {
                "recipient": {
                    "type": "string",
                    "description": "Contact name (e.g. 'Mom') or phone number.",
                },
                "message": {
                    "type": "string",
                    "description": "The message text to send.",
                },
            },
            "required": ["recipient", "message"],
        },
    },
    {
        "name": "set_volume",
        "description": "Control Mac system volume: raise, lower, mute, unmute, or set to a specific level.",
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "One of: up, down, mute, unmute, set, max.",
                },
                "level": {
                    "type": "integer",
                    "description": "Volume level 0–100. Only used when action is 'set'.",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "set_timer",
        "description": "Set a countdown timer that speaks an alert when it finishes.",
        "input_schema": {
            "type": "object",
            "properties": {
                "seconds": {
                    "type": "integer",
                    "description": "Duration in seconds. Convert minutes/hours before passing.",
                },
                "label": {
                    "type": "string",
                    "description": "Name for the timer, e.g. 'pasta', 'meeting', 'workout'.",
                },
            },
            "required": ["seconds"],
        },
    },
    {
        "name": "cancel_timer",
        "description": "Cancel an active timer by name.",
        "input_schema": {
            "type": "object",
            "properties": {
                "label": {
                    "type": "string",
                    "description": "Name of the timer to cancel.",
                },
            },
            "required": [],
        },
    },
    {
        "name": "get_assignments",
        "description": "Get upcoming Moodle assignments and their due dates.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "get_schedule",
        "description": "Get upcoming Moodle events and class schedule for the next 7 days.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "read_course_outlines",
        "description": "Download and read course outline PDFs from Moodle to find assignment deadlines, quiz dates, midterms, and final exam dates.",
        "input_schema": {
            "type": "object",
            "properties": {
                "course": {
                    "type": "string",
                    "description": "Optional course name to filter, e.g. 'COMP 228'. Leave empty to read all courses.",
                },
            },
            "required": [],
        },
    },
]

TOOL_DISPATCH = {
    "open_app":        lambda inp: open_app(inp["app_name"]),
    "web_search":      lambda inp: web_search(inp["query"]),
    "get_weather":     lambda inp: get_weather(inp.get("location", "")),
    "open_recent_file": lambda inp: open_recent_file(inp.get("directory", "")),
    "get_datetime":    lambda _: get_datetime(),
    "spotify_control": lambda inp: spotify_control(inp["action"], inp.get("query", "")),
    "send_imessage":   lambda inp: send_imessage(inp["recipient"], inp["message"]),
    "set_volume":      lambda inp: set_volume(inp["action"], inp.get("level")),
    "set_timer":       lambda inp: set_timer(inp["seconds"], inp.get("label", "Timer")),
    "cancel_timer":    lambda inp: cancel_timer(inp.get("label", "Timer")),
    "get_assignments":      lambda _: get_assignments(),
    "get_schedule":         lambda _: get_schedule(),
    "read_course_outlines": lambda inp: read_course_outlines(inp.get("course", "")),
}

# Convert Anthropic-style tool schema to OpenAI format
OPENAI_TOOLS = [
    {"type": "function", "function": {
        "name": t["name"],
        "description": t["description"],
        "parameters": t["input_schema"],
    }}
    for t in TOOLS
]

MAX_HISTORY_TURNS = 10


class JarvisAgent:
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set. Add it to your .env file.")
        self._client  = OpenAI(api_key=OPENAI_API_KEY)
        self._history = []

    def clear_history(self):
        self._history = []
        print("[brain] Conversation history cleared.")

    def process(self, user_text: str) -> str:
        try:
            return self._run(user_text)
        except Exception as e:
            print(f"[brain] Error: {e}")
            return "I'm having trouble connecting right now. Please try again."

    def _run(self, user_text: str) -> str:
        import json
        messages = (
            [{"role": "system", "content": SYSTEM_PROMPT}]
            + list(self._history)
            + [{"role": "user", "content": user_text}]
        )

        while True:
            response = self._client.chat.completions.create(
                model=OPENAI_MODEL,
                max_tokens=512,
                tools=OPENAI_TOOLS,
                messages=messages,
            )

            msg = response.choices[0].message
            finish = response.choices[0].finish_reason

            if finish == "tool_calls":
                messages.append(msg)
                for tc in msg.tool_calls:
                    print(f"[brain] Tool call: {tc.function.name}({tc.function.arguments})")
                    inp = json.loads(tc.function.arguments)
                    handler = TOOL_DISPATCH.get(tc.function.name)
                    result = handler(inp) if handler else f"Unknown tool: {tc.function.name}"
                    print(f"[brain] Tool result: {result}")
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": str(result),
                    })
            else:
                reply = (msg.content or "").strip() or "I'm not sure how to respond to that."
                self._save_turn(user_text, reply)
                return reply

    def _save_turn(self, user_text: str, reply: str):
        self._history.append({"role": "user",      "content": user_text})
        self._history.append({"role": "assistant",  "content": reply})
        if len(self._history) > MAX_HISTORY_TURNS * 2:
            self._history = self._history[-(MAX_HISTORY_TURNS * 2):]
