import subprocess
import concurrent.futures
from datetime import datetime
from zoneinfo import ZoneInfo

import psutil
import requests
import yfinance as yf

from config import (
    DEFAULT_CITY, DEFAULT_LAT, DEFAULT_LON,
    STOCK_TICKERS, NOTION_API_KEY,
)

MONTREAL = ZoneInfo("America/Montreal")
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WMO = {
    0: "Clear Sky", 1: "Mainly Clear", 2: "Partly Cloudy", 3: "Overcast",
    45: "Fog", 48: "Icy Fog",
    51: "Light Drizzle", 53: "Drizzle", 55: "Heavy Drizzle",
    61: "Light Rain", 63: "Rain", 65: "Heavy Rain",
    71: "Light Snow", 73: "Snow", 75: "Heavy Snow",
    80: "Showers", 81: "Moderate Showers", 82: "Heavy Showers",
    95: "Thunderstorm", 99: "Severe Thunderstorm",
}

_CALENDAR_SCRIPT = """
tell application "Calendar"
    set theDate to current date
    set startOfDay to theDate - (time of theDate)
    set endOfDay to startOfDay + (24 * 60 * 60)
    set output to ""
    repeat with aCal in every calendar
        try
            set calEvents to (every event of aCal whose start date >= startOfDay and start date < endOfDay)
            repeat with anEvent in calEvents
                set t to time string of (start date of anEvent)
                set n to summary of anEvent
                set output to output & t & "|" & n & "||"
            end repeat
        end try
    end repeat
    return output
end tell
"""


def _get_weather():
    try:
        resp = requests.get(WEATHER_URL, params={
            "latitude": DEFAULT_LAT, "longitude": DEFAULT_LON,
            "current_weather": "true",
        }, timeout=5)
        cw = resp.json()["current_weather"]
        return {
            "temp": round(cw["temperature"]),
            "wind": cw["windspeed"],
            "condition": WMO.get(cw["weathercode"], "Unknown"),
            "city": DEFAULT_CITY,
        }
    except Exception as e:
        return {"temp": "—", "wind": "—", "condition": "Unavailable", "city": DEFAULT_CITY, "error": str(e)}


def _get_calendar():
    try:
        result = subprocess.run(
            ["osascript", "-e", _CALENDAR_SCRIPT],
            capture_output=True, text=True, timeout=8,
        )
        raw = result.stdout.strip()
        events = []
        for part in raw.split("||"):
            part = part.strip()
            if "|" in part:
                time_str, title = part.split("|", 1)
                try:
                    t = datetime.strptime(time_str.strip(), "%I:%M:%S %p")
                    display_time = t.strftime("%-I:%M %p")
                    sort_key = t.hour * 60 + t.minute
                except Exception:
                    display_time = time_str.strip()
                    sort_key = 0
                events.append({"time": display_time, "title": title.strip(), "_sort": sort_key})
        events.sort(key=lambda e: e["_sort"])
        for e in events:
            del e["_sort"]
        return events[:6]
    except Exception as e:
        return [{"time": "", "title": f"Error: {e}"}]


def _get_stocks():
    results = []
    for ticker in STOCK_TICKERS:
        try:
            hist = yf.Ticker(ticker).history(period="2d")
            if len(hist) >= 2:
                cur  = hist["Close"].iloc[-1]
                prev = hist["Close"].iloc[-2]
                pct  = ((cur - prev) / prev) * 100
                results.append({
                    "ticker": ticker,
                    "price": f"{cur:,.2f}",
                    "change": f"{pct:+.2f}%",
                    "positive": bool(pct >= 0),
                })
            else:
                results.append({"ticker": ticker, "price": "—", "change": "—", "positive": True})
        except Exception:
            results.append({"ticker": ticker, "price": "—", "change": "—", "positive": True})
    return results


def _get_notion():
    if not NOTION_API_KEY:
        return {"configured": False, "pages": []}
    try:
        resp = requests.post(
            "https://api.notion.com/v1/search",
            headers={
                "Authorization": f"Bearer {NOTION_API_KEY}",
                "Notion-Version": "2022-06-28",
                "Content-Type": "application/json",
            },
            json={"sort": {"direction": "descending", "timestamp": "last_edited_time"}, "page_size": 6},
            timeout=6,
        )
        pages = []
        for r in resp.json().get("results", []):
            if r["object"] == "page":
                title = "Untitled"
                for prop in r.get("properties", {}).values():
                    if prop.get("type") == "title":
                        arr = prop.get("title", [])
                        if arr:
                            title = arr[0].get("plain_text", "Untitled")
                        break
                pages.append(title)
        return {"configured": True, "pages": pages}
    except Exception as e:
        return {"configured": True, "pages": [], "error": str(e)}


def _get_system():
    cpu = psutil.cpu_percent(interval=0.3)
    ram = psutil.virtual_memory()
    bat = psutil.sensors_battery()
    return {
        "cpu": round(cpu),
        "ram_used": round(ram.used  / (1024 ** 3), 1),
        "ram_total": round(ram.total / (1024 ** 3), 1),
        "ram_pct": round(ram.percent),
        "battery": round(bat.percent) if bat else None,
        "charging": bat.power_plugged if bat else None,
    }


def fetch_all(greeting: str) -> dict:
    now = datetime.now(MONTREAL)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        fw = ex.submit(_get_weather)
        fc = ex.submit(_get_calendar)
        fs = ex.submit(_get_stocks)
        fn = ex.submit(_get_notion)
        fsy = ex.submit(_get_system)
        return {
            "greeting":  greeting,
            "time":      now.strftime("%-I:%M %p"),
            "date":      now.strftime("%A, %B %-d %Y").upper(),
            "weather":   fw.result(timeout=10),
            "calendar":  fc.result(timeout=10),
            "stocks":    fs.result(timeout=15),
            "notion":    fn.result(timeout=10),
            "system":    fsy.result(timeout=5),
        }
