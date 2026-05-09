#!/usr/bin/env python3
"""Jarvis — voice-activated AI assistant for macOS."""

import sys
import os
import json
import time
import tempfile
import subprocess
import threading
from datetime import datetime
from zoneinfo import ZoneInfo

INTRO_AUDIO = os.path.join(os.path.dirname(__file__), "assets", "intro.mp3")
INTRO_PHRASES = {
    "introduce yourself", "who are you", "tell me about yourself",
    "what are you", "what can you do", "introduce", "your introduction",
    "present yourself", "what's your name", "what is your name",
}
RESET_PHRASES = {
    "clear history", "forget everything", "reset memory",
    "start over", "clear memory", "forget that",
}

def _is_intro_request(text: str) -> bool:
    t = text.lower().strip(" .?!")
    return any(phrase in t for phrase in INTRO_PHRASES)

def _is_reset_request(text: str) -> bool:
    t = text.lower().strip(" .?!")
    return any(phrase in t for phrase in RESET_PHRASES)


from wake_word.detector import WakeWordDetector
from audio.recorder     import AudioRecorder
from brain.agent        import JarvisAgent
from voice.speaker      import Speaker
from ui.state           import JarvisState, Status
from ui.menu_bar        import JarvisMenuBar

_hud_proc = None  # track running HUD subprocess


def _show_hud(greeting: str = ""):
    global _hud_proc
    # Don't open a second HUD if one is already running
    if _hud_proc is not None and _hud_proc.poll() is None:
        return
    from dashboard.data_fetcher import fetch_all
    data = fetch_all(greeting or "All systems online.")
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
    json.dump(data, tmp, default=str)
    tmp.close()
    hud_script = os.path.join(os.path.dirname(__file__), "dashboard", "hud_window.py")
    _hud_proc = subprocess.Popen([sys.executable, hud_script, tmp.name])


def _pipeline(state, detector, recorder, agent, speaker,
              trigger_event, stop_event):
    while not stop_event.is_set():
        state.update(Status.SLEEPING)

        activation, inline_cmd = detector.listen(trigger_event)
        if stop_event.is_set():
            break

        state.update(Status.LISTENING)
        if activation == "clap":
            threading.Thread(target=_show_hud, args=("",), daemon=True).start()
            subprocess.Popen(["afplay", "/System/Library/Sounds/Glass.aiff"])
            continue

        if activation == "greeting":
            state.update(Status.THINKING)
            response = agent.process(
                f"Give me a brief status update. Current time: "
                f"{datetime.now(ZoneInfo('America/Montreal')).strftime('%-I:%M %p')}. "
                f"Include the time and wish me well based on time of day. Keep it to 2 sentences max."
            )
            state.update(Status.RESPONDING, response=response)
            speaker.say(response)
            continue

        # If the command was already in the wake phrase, use it directly
        if inline_cmd and len(inline_cmd) > 3:
            print(f"[jarvis] Inline command: '{inline_cmd}'")
            text = inline_cmd
        else:
            # Say "Yes?" then wait for mic to settle before recording
            speaker.say("Yes?")
            time.sleep(0.4)
            print("[jarvis] >>> Listening for your command — speak now <<<")
            text = recorder.record()

        if not text or len(text.strip()) < 3:
            threading.Thread(
                target=speaker.say,
                args=("I didn't catch that. Try again.",),
                daemon=True,
            ).start()
            continue

        state.update(Status.THINKING, heard=text)

        if _is_intro_request(text) and os.path.exists(INTRO_AUDIO):
            state.update(Status.RESPONDING, response="*playing introduction*")
            speaker.play_file(INTRO_AUDIO)
            continue

        if _is_reset_request(text):
            agent.clear_history()
            state.update(Status.RESPONDING, response="Memory cleared.")
            threading.Thread(target=speaker.say, args=("Memory cleared, sir.",), daemon=True).start()
            continue

        response = agent.process(text)

        state.update(Status.RESPONDING, response=response)
        speaker.say(response)


def main():
    print("=== Jarvis starting up ===")

    try:
        speaker  = Speaker()
        detector = WakeWordDetector()
        recorder = AudioRecorder()
        agent    = JarvisAgent()
    except Exception as e:
        print(f"[error] Failed to initialise: {e}")
        sys.exit(1)

    state         = JarvisState()
    trigger_event = threading.Event()
    stop_event    = threading.Event()

    threading.Thread(
        target=_pipeline,
        args=(state, detector, recorder, agent, speaker,
              trigger_event, stop_event),
        daemon=True,
    ).start()

    JarvisMenuBar(state, trigger_event, stop_event).run()


if __name__ == "__main__":
    main()
