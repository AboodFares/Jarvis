from datetime import datetime


def get_datetime() -> str:
    now = datetime.now()
    day = now.strftime("%A")
    date = now.strftime("%B %-d, %Y")
    time = now.strftime("%-I:%M %p")
    return f"It's {day}, {date}, {time}."
