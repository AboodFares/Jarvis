#!/usr/bin/env python3
"""Run this directly to preview the HUD: venv/bin/python preview_hud.py"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import webview
from dashboard.hud_html import build

data = {
    "greeting": "All systems online.",
    "time": "3:45 PM",
    "date": "WEDNESDAY, MAY 7 2026",
    "weather": {"temp": 18, "wind": 12, "condition": "Partly Cloudy", "city": "Montreal"},
    "stocks": [
        {"ticker": "AAPL", "price": "$189.42", "change": "+1.23%", "positive": True},
        {"ticker": "TSLA", "price": "$242.10", "change": "-0.87%", "positive": False},
        {"ticker": "NVDA", "price": "$875.30", "change": "+2.45%", "positive": True},
    ],
    "system": {"cpu": 34, "ram_used": 9.2, "ram_total": 16.0, "ram_pct": 57, "battery": 82, "charging": False},
    "calendar": [],
    "notion": {"configured": False, "pages": []},
}

html = build(data)


class Api:
    def __init__(self): self.win = None
    def close_hud(self):
        if self.win: self.win.destroy()
    def get_state(self): return "sleeping"


api = Api()
api.win = webview.create_window(
    "Jarvis HUD", html=html,
    fullscreen=True, frameless=True,
    background_color="#010b1a", js_api=api,
)
webview.start()
