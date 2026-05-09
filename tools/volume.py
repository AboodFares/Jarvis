import subprocess


def set_volume(action: str, level: int = None) -> str:
    action = action.lower().strip()

    if action == "mute":
        script = "set volume output muted true"
        label  = "Muted."
    elif action in ("unmute", "unmuted"):
        script = "set volume output muted false"
        label  = "Unmuted."
    elif action in ("up", "increase", "louder"):
        script = "set volume output volume (min((output volume of (get volume settings)) + 15, 100))"
        label  = "Volume up."
    elif action in ("down", "decrease", "quieter", "lower"):
        script = "set volume output volume (max((output volume of (get volume settings)) - 15, 0))"
        label  = "Volume down."
    elif action == "set" and level is not None:
        level  = max(0, min(100, level))
        script = f"set volume output volume {level}"
        label  = f"Volume set to {level}%."
    elif action == "max":
        script = "set volume output volume 100"
        label  = "Volume maxed."
    elif action in ("off", "zero", "silent"):
        script = "set volume output volume 0"
        label  = "Volume set to zero."
    else:
        return f"Unknown volume action '{action}'. Try up, down, mute, unmute, or set."

    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=5,
        )
        if result.returncode == 0:
            return label
        return f"Volume error: {result.stderr.strip()}"
    except Exception as e:
        return f"Error controlling volume: {e}"
