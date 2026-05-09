import subprocess
from urllib.parse import quote

ACTIONS = {
    "play":     "play",
    "pause":    "pause",
    "stop":     "pause",
    "next":     "next track",
    "skip":     "next track",
    "previous": "previous track",
    "back":     "previous track",
    "prev":     "previous track",
}


def spotify_control(action: str, query: str = "") -> str:
    action = action.lower().strip()

    if action == "play" and query:
        # Open Spotify search — lets Spotify find and play the song
        search_url = f"spotify:search:{quote(query)}"
        result = subprocess.run(["open", search_url], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return f"Searching Spotify for '{query}'."
        return f"Could not search Spotify: {result.stderr.strip()}"

    script_cmd = ACTIONS.get(action)
    if not script_cmd:
        return f"Unknown Spotify action '{action}'. Try play, pause, next, or previous."

    result = subprocess.run(
        ["osascript", "-e", f'tell application "Spotify" to {script_cmd}'],
        capture_output=True, text=True, timeout=5,
    )
    if result.returncode == 0:
        return f"Spotify: {action}."
    return f"Spotify error — is Spotify open? ({result.stderr.strip()})"
