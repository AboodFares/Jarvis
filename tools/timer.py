import subprocess
import threading

_active_timers: dict[str, threading.Timer] = {}


def _format_duration(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    parts = []
    if h: parts.append(f"{h} hour{'s' if h != 1 else ''}")
    if m: parts.append(f"{m} minute{'s' if m != 1 else ''}")
    if s: parts.append(f"{s} second{'s' if s != 1 else ''}")
    return " and ".join(parts) if parts else "0 seconds"


def set_timer(seconds: int, label: str = "Timer") -> str:
    if seconds <= 0:
        return "Duration must be greater than zero."

    def _ring():
        subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"], check=False)
        subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"], check=False)
        subprocess.run(["say", f"{label} is done"], check=False)
        _active_timers.pop(label, None)

    # Cancel existing timer with same label
    if label in _active_timers:
        _active_timers[label].cancel()

    t = threading.Timer(seconds, _ring)
    t.daemon = True
    t.start()
    _active_timers[label] = t

    return f"{label} set for {_format_duration(seconds)}."


def cancel_timer(label: str = "Timer") -> str:
    t = _active_timers.pop(label, None)
    if t:
        t.cancel()
        return f"{label} cancelled."
    return f"No active timer named '{label}'."


def list_timers() -> str:
    if not _active_timers:
        return "No active timers."
    return "Active timers: " + ", ".join(_active_timers.keys())
