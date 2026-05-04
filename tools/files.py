import os
import glob
import subprocess


def open_recent_file(directory: str = "") -> str:
    search_dir = os.path.expanduser(directory) if directory else os.path.expanduser("~/Desktop")

    if not os.path.isdir(search_dir):
        return f"Directory not found: {search_dir}"

    files = [
        f for f in glob.glob(os.path.join(search_dir, "*"))
        if os.path.isfile(f)
    ]
    if not files:
        return f"No files found in {search_dir}."

    recent = max(files, key=os.path.getmtime)
    try:
        subprocess.run(["open", recent], check=True, timeout=10)
        return f"Opened most recent file: {os.path.basename(recent)}"
    except Exception as e:
        return f"Could not open file '{recent}': {e}"
