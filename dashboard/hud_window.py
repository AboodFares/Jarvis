#!/usr/bin/env python3
"""Standalone subprocess that renders the Jarvis HUD via pywebview."""
import sys
import json
import os

import webview

data_path = sys.argv[1]
with open(data_path) as f:
    data = json.load(f)
os.remove(data_path)

# Import from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dashboard.hud_html import build

html = build(data)


STATE_FILE = "/tmp/jarvis_hud_state.json"


class Api:
    def __init__(self):
        self.win = None

    def close_hud(self):
        if self.win:
            self.win.destroy()

    def get_state(self):
        try:
            with open(STATE_FILE) as f:
                return json.load(f).get("state", "sleeping")
        except Exception:
            return "sleeping"


api = Api()
api.win = webview.create_window(
    "Jarvis HUD",
    html=html,
    fullscreen=True,
    frameless=True,
    background_color="#010b1a",
    js_api=api,
)
webview.start()
