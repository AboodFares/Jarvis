from AppKit import (
    NSPanel, NSColor, NSTextField, NSFont, NSScreen,
)
from Foundation import NSMakeRect

NSBorderlessWindowMask             = 0
NSBackingStoreBuffered             = 2
NSFloatingWindowLevel              = 3
NSWindowCollectionBehaviorCanJoinAllSpaces = 1
NSWindowCollectionBehaviorStationary      = 16

_STATUS = {
    "SLEEPING":   ("Sleeping...",   (0.50, 0.50, 0.50), ""),
    "LISTENING":  ("Listening...",  (0.00, 0.67, 1.00), ""),
    "THINKING":   ("Thinking...",   (1.00, 0.65, 0.00), ""),
    "RESPONDING": ("Responding...", (0.00, 0.80, 0.40), ""),
}

W, H = 310, 88


class JarvisOverlay:
    def __init__(self):
        self._panel        = None
        self._status_field = None
        self._text_field   = None

    def setup(self):
        """Create the floating panel. Must be called from the main thread."""
        frame = NSScreen.mainScreen().frame()
        x = frame.size.width  - W - 20
        y = 80

        panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(x, y, W, H),
            NSBorderlessWindowMask,
            NSBackingStoreBuffered,
            False,
        )
        panel.setLevel_(NSFloatingWindowLevel)
        panel.setOpaque_(False)
        panel.setBackgroundColor_(
            NSColor.colorWithRed_green_blue_alpha_(0.06, 0.06, 0.14, 0.92)
        )
        panel.setHasShadow_(True)
        panel.setMovableByWindowBackground_(True)
        panel.setCollectionBehavior_(
            NSWindowCollectionBehaviorCanJoinAllSpaces |
            NSWindowCollectionBehaviorStationary
        )
        panel.setBecomesKeyOnlyIfNeeded_(True)

        content = panel.contentView()

        # Dot + status line
        sf = NSTextField.alloc().initWithFrame_(NSMakeRect(16, H - 32, W - 32, 18))
        sf.setStringValue_("● Sleeping...")
        sf.setEditable_(False)
        sf.setBordered_(False)
        sf.setDrawsBackground_(False)
        sf.setTextColor_(NSColor.colorWithRed_green_blue_alpha_(0.5, 0.5, 0.5, 1.0))
        sf.setFont_(NSFont.systemFontOfSize_(11))
        content.addSubview_(sf)
        self._status_field = sf

        # Main text
        tf = NSTextField.alloc().initWithFrame_(NSMakeRect(16, 10, W - 32, 38))
        tf.setStringValue_("")
        tf.setEditable_(False)
        tf.setBordered_(False)
        tf.setDrawsBackground_(False)
        tf.setTextColor_(NSColor.whiteColor())
        tf.setFont_(NSFont.boldSystemFontOfSize_(13))
        content.addSubview_(tf)
        self._text_field = tf

        panel.orderFront_(None)
        self._panel = panel

    def update(self, status_name: str, heard: str, response: str):
        """Refresh the overlay. Must be called from the main thread."""
        if not self._panel:
            return

        label, (r, g, b), _ = _STATUS.get(status_name, _STATUS["SLEEPING"])

        self._status_field.setStringValue_(f"● {label}")
        self._status_field.setTextColor_(
            NSColor.colorWithRed_green_blue_alpha_(r, g, b, 1.0)
        )

        if status_name == "THINKING":
            self._text_field.setStringValue_(f'"{heard}"' if heard else "")
        elif status_name == "RESPONDING":
            self._text_field.setStringValue_(response)
        else:
            self._text_field.setStringValue_("")
