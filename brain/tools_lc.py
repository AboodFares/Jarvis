"""LangChain tool definitions for Jarvis.

This module is the *framework layer*. The real logic still lives in the plain
functions under ``tools/`` — here we simply wrap each one with LangChain's
``@tool`` decorator so LangGraph knows:

  * the tool's **name** (taken from the wrapper function's name),
  * its **description** (taken from the docstring — this is what the LLM reads
    to decide when to call it), and
  * its **argument schema** (inferred from the type hints + the ``Args:`` block
    in the docstring when ``parse_docstring=True``).

Keeping the wrappers here means ``tools/*.py`` stay pure, importable, and easy to
unit-test on their own, while all the "LangChain-flavoured" glue lives in one
place.
"""

from typing import Optional

from langchain_core.tools import tool

# Import the raw implementations under private aliases so the public tool names
# (the wrapper functions below) match what the model calls.
from tools.apps import open_app as _open_app
from tools.search import web_search as _web_search
from tools.weather import get_weather as _get_weather
from tools.files import open_recent_file as _open_recent_file
from tools.datetime_tool import get_datetime as _get_datetime
from tools.spotify import spotify_control as _spotify_control
from tools.imessage import send_imessage as _send_imessage
from tools.volume import set_volume as _set_volume
from tools.timer import set_timer as _set_timer, cancel_timer as _cancel_timer
from tools.moodle import (
    get_assignments as _get_assignments,
    get_schedule as _get_schedule,
    read_course_outlines as _read_course_outlines,
)


@tool(parse_docstring=True)
def open_app(app_name: str) -> str:
    """Open a macOS application by name.

    Args:
        app_name: Application name, e.g. 'Chrome', 'VS Code', 'Finder'.
    """
    return _open_app(app_name)


@tool(parse_docstring=True)
def web_search(query: str) -> str:
    """Open a web browser and perform a Google search.

    Args:
        query: The search query.
    """
    return _web_search(query)


@tool(parse_docstring=True)
def get_weather(location: str = "") -> str:
    """Get current weather for a city using the Open-Meteo API (no API key needed).

    Args:
        location: City name. Leave empty to use the default location.
    """
    return _get_weather(location)


@tool(parse_docstring=True)
def open_recent_file(directory: str = "") -> str:
    """Open the most recently modified file in a directory.

    Args:
        directory: Directory path to search. Defaults to ~/Desktop if empty.
    """
    return _open_recent_file(directory)


@tool
def get_datetime() -> str:
    """Get the current date and time."""
    return _get_datetime()


@tool(parse_docstring=True)
def spotify_control(action: str, query: str = "") -> str:
    """Control Spotify: play, pause, next track, previous track, or play a specific song/artist.

    Args:
        action: Action to perform: 'play', 'pause', 'next', 'previous'.
        query: Song or artist name to search and play. Only used when action is 'play'.
    """
    return _spotify_control(action, query)


@tool(parse_docstring=True)
def send_imessage(recipient: str, message: str) -> str:
    """Send an iMessage or SMS to a contact by name or phone number.

    Args:
        recipient: Contact name (e.g. 'Mom') or phone number.
        message: The message text to send.
    """
    return _send_imessage(recipient, message)


@tool(parse_docstring=True)
def set_volume(action: str, level: Optional[int] = None) -> str:
    """Control Mac system volume: raise, lower, mute, unmute, or set to a specific level.

    Args:
        action: One of: up, down, mute, unmute, set, max.
        level: Volume level 0-100. Only used when action is 'set'.
    """
    return _set_volume(action, level)


@tool(parse_docstring=True)
def set_timer(seconds: int, label: str = "Timer") -> str:
    """Set a countdown timer that speaks an alert when it finishes.

    Args:
        seconds: Duration in seconds. Convert minutes/hours before passing.
        label: Name for the timer, e.g. 'pasta', 'meeting', 'workout'.
    """
    return _set_timer(seconds, label)


@tool(parse_docstring=True)
def cancel_timer(label: str = "Timer") -> str:
    """Cancel an active timer by name.

    Args:
        label: Name of the timer to cancel.
    """
    return _cancel_timer(label)


@tool
def get_assignments() -> str:
    """Get upcoming Moodle assignments and their due dates."""
    return _get_assignments()


@tool
def get_schedule() -> str:
    """Get upcoming Moodle events and class schedule for the next 7 days."""
    return _get_schedule()


@tool(parse_docstring=True)
def read_course_outlines(course: str = "") -> str:
    """Download and read course outline PDFs from Moodle to find assignment deadlines, quiz dates, midterms, and final exam dates.

    Args:
        course: Optional course name to filter, e.g. 'COMP 228'. Leave empty to read all courses.
    """
    return _read_course_outlines(course)


# The full tool set handed to the LLM — same 13 tools the manual loop exposed,
# in the same order. (Note: tools/timer.py also defines list_timers(), but the
# original agent never registered it, so we don't either — behavior unchanged.)
ALL_TOOLS = [
    open_app,
    web_search,
    get_weather,
    open_recent_file,
    get_datetime,
    spotify_control,
    send_imessage,
    set_volume,
    set_timer,
    cancel_timer,
    get_assignments,
    get_schedule,
    read_course_outlines,
]
