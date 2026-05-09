import time
import threading
import numpy as np
import pyaudio
import whisper
from config import (
    SAMPLE_RATE, RECORD_CHUNK,
    CLAP_THRESHOLD, CLAP_MIN_GAP, CLAP_MAX_GAP,
)

WINDOW_SECONDS = 3
WAKE_KEYWORD   = "jarvis"
GREETING_PHRASE = "hey jarvis"


CLAP_COOLDOWN = 12.0  # seconds to ignore claps after an activation (covers say voice feedback)


class WakeWordDetector:
    def __init__(self):
        print("[wake word] Loading Whisper tiny model...")
        self._model = whisper.load_model("tiny")
        self._audio = pyaudio.PyAudio()
        self._last_activation = 0.0  # persists across listen() calls

    def listen(self, trigger_event: threading.Event = None) -> str:
        """
        Block until one of these fires:
          • 'Jarvis' heard by Whisper
          • Double clap detected
          • trigger_event set (menu bar button)
        """
        chunks_per_window = int(SAMPLE_RATE * WINDOW_SECONDS / RECORD_CHUNK)
        stream = self._audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=SAMPLE_RATE,
            input=True,
            frames_per_buffer=RECORD_CHUNK,
        )
        # Drain residual audio so speaker feedback doesn't trigger immediately
        drain_chunks = int(SAMPLE_RATE * 1.5 / RECORD_CHUNK)
        for _ in range(drain_chunks):
            stream.read(RECORD_CHUNK, exception_on_overflow=False)

        print("[wake word] Listening — say 'Hey Jarvis' or double clap...")

        buffer        = []
        last_clap_at  = None   # timestamp of the most recent valid clap
        in_clap       = False  # prevents one loud burst counting twice

        try:
            while True:
                # ── Manual trigger from menu bar ──────────────────────────
                if trigger_event and trigger_event.is_set():
                    trigger_event.clear()
                    return ("trigger", "")

                raw = stream.read(RECORD_CHUNK, exception_on_overflow=False)

                # ── Clap detection ────────────────────────────────────────
                chunk = np.frombuffer(raw, dtype=np.int16)
                rms   = float(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))

                if rms >= CLAP_THRESHOLD and not in_clap:
                    in_clap = True
                    now = time.time()
                    # Ignore clap echo for CLAP_COOLDOWN seconds after last activation
                    if now - self._last_activation < CLAP_COOLDOWN:
                        pass
                    elif last_clap_at and CLAP_MIN_GAP < (now - last_clap_at) < CLAP_MAX_GAP:
                        self._last_activation = now
                        print("[wake word] Double clap detected!")
                        return ("clap", "")
                    else:
                        last_clap_at = now
                elif rms < CLAP_THRESHOLD * 0.4:
                    in_clap = False  # reset once audio drops back to quiet

                # ── Whisper wake word (every WINDOW_SECONDS) ──────────────
                buffer.append(raw)
                if len(buffer) >= chunks_per_window:
                    text = self._transcribe(buffer).lower()
                    print(f"[wake word] heard: '{text.strip()}'")
                    if GREETING_PHRASE in text:
                        print("[wake word] Greeting detected!")
                        return ("greeting", "")
                    elif WAKE_KEYWORD in text:
                        print("[wake word] Wake word detected!")
                        # Extract anything said after "jarvis" as an inline command
                        idx = text.find(WAKE_KEYWORD) + len(WAKE_KEYWORD)
                        remainder = text[idx:].strip(" .,!?")
                        return ("wake_word", remainder)
                    buffer = []

        finally:
            stream.stop_stream()
            stream.close()

    def _transcribe(self, frames: list) -> str:
        audio = np.frombuffer(b"".join(frames), dtype=np.int16).astype(np.float32) / 32768.0
        # Skip transcription if audio is too quiet — avoids hallucinations on silence
        rms = float(np.sqrt(np.mean(audio ** 2)))
        if rms < 0.012:
            return ""
        try:
            result = self._model.transcribe(
                audio,
                language="en",
                fp16=False,
                no_speech_threshold=0.9,
                condition_on_previous_text=False,
            )
            return result["text"]
        except Exception:
            return ""

    def close(self):
        self._audio.terminate()
