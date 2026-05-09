import io
import requests
import pdfplumber
from openai import OpenAI
from datetime import datetime
from zoneinfo import ZoneInfo
from config import MOODLE_URL, MOODLE_TOKEN, OPENAI_API_KEY, OPENAI_MODEL

MONTREAL = ZoneInfo("America/Montreal")
OUTLINE_KEYWORDS = {"outline", "syllabus", "schedule", "course guide", "plan de cours"}


def _call(function: str, **params) -> dict:
    resp = requests.get(
        f"{MOODLE_URL}/webservice/rest/server.php",
        params={
            "wstoken": MOODLE_TOKEN,
            "wsfunction": function,
            "moodlewsrestformat": "json",
            **params,
        },
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, dict) and "exception" in data:
        raise RuntimeError(data.get("message", "Moodle API error"))
    return data


def get_assignments() -> str:
    if not MOODLE_TOKEN or not MOODLE_URL:
        return "Moodle is not configured. Add MOODLE_TOKEN and MOODLE_URL to your .env file."
    try:
        now = datetime.now(MONTREAL)
        now_ts = int(now.timestamp())
        far_future = now_ts + 90 * 24 * 3600  # 90 days ahead

        # Pull all upcoming calendar events (includes assignments, quizzes, everything)
        events = _call(
            "core_calendar_get_action_events_by_timesort",
            timesortfrom=now_ts,
            timesortto=far_future,
            limitnum=50,
        )

        items = events.get("events", [])
        if not items:
            return "No upcoming assignments or quizzes found on Moodle."

        upcoming = []
        for e in items:
            ts = e.get("timesort") or e.get("timestart", 0)
            if ts < now_ts:
                continue
            dt = datetime.fromtimestamp(ts, MONTREAL)
            upcoming.append({
                "name":   e.get("name", "Unknown"),
                "course": e.get("course", {}).get("fullname", ""),
                "type":   e.get("modulename", "task"),
                "due":    dt,
                "due_str": dt.strftime("%A, %B %-d at %-I:%M %p"),
            })

        upcoming.sort(key=lambda x: x["due"])

        lines = [f"You have {len(upcoming)} upcoming item{'s' if len(upcoming) != 1 else ''} on Moodle:"]
        for a in upcoming[:6]:
            kind = "quiz" if "quiz" in a["type"].lower() else "assignment"
            course = f" for {a['course']}" if a["course"] else ""
            lines.append(f"{a['name']}{course}, due {a['due_str']}.")
        if len(upcoming) > 6:
            lines.append(f"And {len(upcoming) - 6} more.")
        return " ".join(lines)

    except Exception as e:
        return f"Could not fetch Moodle data: {e}"


def get_schedule() -> str:
    if not MOODLE_TOKEN or not MOODLE_URL:
        return "Moodle is not configured. Add MOODLE_TOKEN and MOODLE_URL to your .env file."
    try:
        now = int(datetime.now(MONTREAL).timestamp())
        week = now + 7 * 24 * 3600

        events = _call(
            "core_calendar_get_action_events_by_timesort",
            timesortfrom=now,
            timesortto=week,
            limitnum=10,
        )

        items = events.get("events", [])
        if not items:
            return "No events scheduled in the next 7 days."

        lines = [f"Here are your next {len(items)} Moodle events:"]
        for e in items:
            dt = datetime.fromtimestamp(e["timesort"], MONTREAL)
            lines.append(f"{e['name']} on {dt.strftime('%A at %-I:%M %p')}.")
        return " ".join(lines)

    except Exception as e:
        return f"Could not fetch schedule: {e}"


def read_course_outlines(course_filter: str = "") -> str:
    """Download course outline PDFs and extract assignments/exam dates using Claude."""
    if not MOODLE_TOKEN or not MOODLE_URL:
        return "Moodle is not configured."
    try:
        userid = _get_userid()
        courses = _call("core_enrol_get_users_courses", userid=userid)

        found_text = []

        for course in courses:
            cname = course["fullname"]
            # Filter by course name if specified
            if course_filter and course_filter.lower() not in cname.lower():
                continue

            contents = _call("core_course_get_contents", courseid=course["id"])
            for section in contents:
                for module in section.get("modules", []):
                    for content in module.get("contents", []):
                        fname = content.get("filename", "").lower()
                        ftype = content.get("type", "")
                        if ftype != "file" or not fname.endswith(".pdf"):
                            continue
                        if not any(kw in fname for kw in OUTLINE_KEYWORDS):
                            continue

                        # Download the PDF
                        fileurl = content["fileurl"]
                        url = f"{fileurl}&token={MOODLE_TOKEN}" if "?" in fileurl else f"{fileurl}?token={MOODLE_TOKEN}"
                        try:
                            resp = requests.get(url, timeout=15)
                            resp.raise_for_status()
                            text = _extract_pdf_text(resp.content)
                            if text.strip():
                                found_text.append(f"=== {cname} — {content['filename']} ===\n{text[:6000]}")
                        except Exception:
                            continue

        if not found_text:
            return "No course outline PDFs found. They may not be uploaded yet."

        combined = "\n\n".join(found_text)
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": (
                    "Extract all assignment deadlines, quiz dates, midterm dates, and final exam dates "
                    "from these course outlines. Format each as: [Course] — [Item name] — [Date/Week]. "
                    "Be concise and only include actual dates or weeks mentioned.\n\n" + combined
                ),
            }],
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Could not read course outlines: {e}"


def _extract_pdf_text(content: bytes) -> str:
    try:
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        return ""


def _get_userid() -> int:
    info = _call("core_webservice_get_site_info")
    return info["userid"]
