import os
import tempfile
import threading

import rumps
from PIL import Image, ImageDraw

from ui.state import JarvisState, Status
from ui.overlay import JarvisOverlay

_ICON_RGB = {
    "SLEEPING":   (110, 110, 110),
    "LISTENING":  (0,   150, 255),
    "THINKING":   (255, 165,   0),
    "RESPONDING": (0,   210, 100),
}
_TITLE = {
    "SLEEPING":   "Jarvis",
    "LISTENING":  "Listening...",
    "THINKING":   "Thinking...",
    "RESPONDING": "Speaking...",
}


def _icon_file(rgb: tuple) -> str:
    img = Image.new("RGBA", (22, 22), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([3, 3, 19, 19], fill=(*rgb, 255))
    f = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    img.save(f.name)
    f.close()
    return f.name


class JarvisMenuBar(rumps.App):
    def __init__(
        self,
        state:         JarvisState,
        trigger_event: threading.Event,
        stop_event:    threading.Event,
        overlay:       JarvisOverlay,
    ):
        super().__init__("Jarvis", quit_button=None)
        self._state         = state
        self._trigger_event = trigger_event
        self._stop_event    = stop_event
        self._overlay       = overlay
        self._last_status   = None

        self._icons = {name: _icon_file(rgb) for name, rgb in _ICON_RGB.items()}
        self.icon   = self._icons["SLEEPING"]
        self.title  = ""

        self.menu = [
            rumps.MenuItem("Wake Jarvis", callback=self._wake),
            None,
            rumps.MenuItem("Quit Jarvis", callback=self._quit),
        ]

        self._overlay.setup()

    @rumps.timer(0.1)
    def _poll(self, _):
        name = self._state.status.name

        if name != self._last_status:
            self._last_status = name
            self.icon  = self._icons[name]

        self._overlay.update(name, self._state.heard, self._state.response)

    def _wake(self, _):
        self._trigger_event.set()

    def _quit(self, _):
        self._stop_event.set()
        for path in self._icons.values():
            try: os.remove(path)
            except OSError: pass
        rumps.quit_application()
