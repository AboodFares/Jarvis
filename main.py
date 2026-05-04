#!/usr/bin/env python3
"""Jarvis — voice-activated AI assistant for macOS."""

import sys
import threading

from wake_word.detector import WakeWordDetector
from audio.recorder     import AudioRecorder
from stt.transcriber    import Transcriber
from brain.agent        import JarvisAgent
from voice.speaker      import Speaker
from ui.state           import JarvisState, Status
from ui.overlay         import JarvisOverlay
from ui.menu_bar        import JarvisMenuBar


def _pipeline(state, detector, recorder, transcriber, agent, speaker,
              trigger_event, stop_event):
    while not stop_event.is_set():
        state.update(Status.SLEEPING)

        detector.listen(trigger_event)
        if stop_event.is_set():
            break

        state.update(Status.LISTENING)
        threading.Thread(target=speaker.say, args=("Yes?",), daemon=True).start()
        audio_bytes = recorder.record()

        text = transcriber.transcribe(audio_bytes)
        if not text:
            threading.Thread(
                target=speaker.say,
                args=("I didn't catch that. Try again.",),
                daemon=True,
            ).start()
            continue

        state.update(Status.THINKING, heard=text)
        response = agent.process(text)

        state.update(Status.RESPONDING, response=response)
        speaker.say(response)


def main():
    print("=== Jarvis starting up ===")

    try:
        speaker     = Speaker()
        detector    = WakeWordDetector()
        recorder    = AudioRecorder()
        transcriber = Transcriber()
        agent       = JarvisAgent()
    except Exception as e:
        print(f"[error] Failed to initialise: {e}")
        sys.exit(1)

    state         = JarvisState()
    trigger_event = threading.Event()
    stop_event    = threading.Event()

    threading.Thread(
        target=_pipeline,
        args=(state, detector, recorder, transcriber, agent,
              speaker, trigger_event, stop_event),
        daemon=True,
    ).start()

    threading.Thread(
        target=speaker.say,
        args=("Jarvis online. Say Hey Jarvis to wake me up.",),
        daemon=True,
    ).start()

    # Main thread: rumps (menu bar) + NSPanel overlay
    overlay = JarvisOverlay()
    JarvisMenuBar(state, trigger_event, stop_event, overlay).run()


if __name__ == "__main__":
    main()
