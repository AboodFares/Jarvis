import json
import threading
from enum import Enum

STATE_FILE = "/tmp/jarvis_hud_state.json"


class Status(Enum):
    SLEEPING   = "sleeping"
    LISTENING  = "listening"
    THINKING   = "thinking"
    RESPONDING = "responding"


class JarvisState:
    def __init__(self):
        self._lock   = threading.Lock()
        self.status   = Status.SLEEPING
        self.heard    = ""
        self.response = ""

    def update(self, status: Status, heard: str = None, response: str = None):
        with self._lock:
            self.status = status
            if heard    is not None: self.heard    = heard
            if response is not None: self.response = response
        try:
            with open(STATE_FILE, "w") as f:
                json.dump({"state": status.name.lower()}, f)
        except Exception:
            pass
