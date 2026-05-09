from datetime import datetime
from zoneinfo import ZoneInfo


def get_datetime() -> str:
    now = datetime.now(ZoneInfo("America/Montreal"))
    day = now.strftime("%A")
    date = now.strftime("%B %-d, %Y")
    time = now.strftime("%-I:%M %p")
    return f"It's {day}, {date}, {time}."
