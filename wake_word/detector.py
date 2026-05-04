import threading
import numpy as np
import pyaudio
import whisper
from config import SAMPLE_RATE, RECORD_CHUNK

WINDOW_SECONDS = 3
WAKE_KEYWORDS  = {"jarvis"}


class WakeWordDetector:
    def __init__(self):
        print("[wake word] Loading Whisper tiny model...")
        self._model = whisper.load_model("tiny")
        self._audio = pyaudio.PyAudio()

    def listen(self, trigger_event: threading.Event = None) -> bool:
        """Block until 'Jarvis' is heard or trigger_event is set."""
        chunks_per_window = int(SAMPLE_RATE * WINDOW_SECONDS / RECORD_CHUNK)
        stream = self._audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=SAMPLE_RATE,
            input=True,
            frames_per_buffer=RECORD_CHUNK,
        )
        print("[wake word] Listening for 'Hey Jarvis'...")
        try:
            while True:
                # Manual trigger from menu bar
                if trigger_event and trigger_event.is_set():
                    trigger_event.clear()
                    return True

                frames = [
                    stream.read(RECORD_CHUNK, exception_on_overflow=False)
                    for _ in range(chunks_per_window)
                ]
                text = self._transcribe(frames).lower()
                print(f"[wake word] heard: '{text.strip()}'")
                if any(kw in text for kw in WAKE_KEYWORDS):
                    print("[wake word] Detected!")
                    return True
        finally:
            stream.stop_stream()
            stream.close()

    def _transcribe(self, frames: list) -> str:
        raw   = b"".join(frames)
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        try:
            result = self._model.transcribe(
                audio, language="en", fp16=False, no_speech_threshold=0.8,
            )
            return result["text"]
        except Exception:
            return ""

    def close(self):
        self._audio.terminate()
