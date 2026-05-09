import subprocess

APP_ALIASES = {
    # Browsers
    "chrome": "Google Chrome",
    "google chrome": "Google Chrome",
    "google": "Google Chrome",
    "safari": "Safari",
    "firefox": "Firefox",
    "arc": "Arc",
    # Editors / Dev
    "cursor": "Cursor",
    "vscode": "Visual Studio Code",
    "vs code": "Visual Studio Code",
    "visual studio code": "Visual Studio Code",
    "xcode": "Xcode",
    "iterm": "iTerm",
    "iterm2": "iTerm2",
    "terminal": "Terminal",
    "warp": "Warp",
    "postman": "Postman",
    # Productivity
    "finder": "Finder",
    "notion": "Notion",
    "obsidian": "Obsidian",
    "notes": "Notes",
    "calendar": "Calendar",
    "mail": "Mail",
    "reminders": "Reminders",
    "maps": "Maps",
    # Communication
    "messages": "Messages",
    "facetime": "FaceTime",
    "slack": "Slack",
    "discord": "Discord",
    "zoom": "Zoom",
    "teams": "Microsoft Teams",
    "whatsapp": "WhatsApp",
    "telegram": "Telegram",
    # Media
    "spotify": "Spotify",
    "music": "Music",
    "photos": "Photos",
    "vlc": "VLC",
    "youtube": "Google Chrome",
    # System
    "settings": "System Preferences",
    "system preferences": "System Preferences",
    "activity monitor": "Activity Monitor",
    "calculator": "Calculator",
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
