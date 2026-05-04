import subprocess

APP_ALIASES = {
    "chrome": "Google Chrome",
    "google chrome": "Google Chrome",
    "vscode": "Visual Studio Code",
    "vs code": "Visual Studio Code",
    "visual studio code": "Visual Studio Code",
    "finder": "Finder",
    "terminal": "Terminal",
    "safari": "Safari",
    "spotify": "Spotify",
    "slack": "Slack",
    "zoom": "Zoom",
    "notes": "Notes",
    "calendar": "Calendar",
    "mail": "Mail",
    "messages": "Messages",
    "facetime": "FaceTime",
    "photos": "Photos",
    "xcode": "Xcode",
    "iterm": "iTerm",
    "iterm2": "iTerm2",
}


def open_app(app_name: str) -> str:
    normalized = app_name.lower().strip()
    resolved = APP_ALIASES.get(normalized, app_name)
    try:
        result = subprocess.run(
            ["open", "-a", resolved],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return f"Opened {resolved}."
        # Fallback: try the original name if alias resolution failed
        if resolved != app_name:
            result2 = subprocess.run(
                ["open", "-a", app_name],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result2.returncode == 0:
                return f"Opened {app_name}."
        return f"Could not open '{app_name}': {result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        return f"Timed out trying to open '{app_name}'."
    except Exception as e:
        return f"Error opening '{app_name}': {e}"
