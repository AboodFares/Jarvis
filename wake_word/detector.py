import time
import threading

import numpy as np
import pyaudio
from openwakeword.model import Model

from config import SAMPLE_RATE, CLAP_THRESHOLD, CLAP_MIN_GAP, CLAP_MAX_GAP

CHUNK         = 1280   # 80ms at 16kHz — required by openwakeword
THRESHOLD     = 0.5    # confidence score to trigger (0.0–1.0)
CLAP_COOLDOWN = 12.0


class WakeWordDetector:
    def __init__(self):
        print("[wake word] Loading openWakeWord (hey_jarvis)...")
        self._model = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")
        self._audio = pyaudio.PyAudio()
        self._last_activation = 0.0

    def listen(self, trigger_event: threading.Event = None) -> tuple:
        """Block until 'Hey Jarvis', double clap, or menu bar trigger."""
        stream = self._audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=SAMPLE_RATE,
            input=True,
            frames_per_buffer=CHUNK,
        )

        # Drain residual audio so speaker feedback doesn't trigger immediately
        for _ in range(int(SAMPLE_RATE * 1.5 / CHUNK)):
            stream.read(CHUNK, exception_on_overflow=False)

        print("[wake word] Listening — say 'Hey Jarvis' or double clap...")

        last_clap_at = None
        in_clap      = False

        try:
            while True:
                if trigger_event and trigger_event.is_set():
                    trigger_event.clear()
                    return ("trigger", "")

                raw = stream.read(CHUNK, exception_on_overflow=False)
                pcm = np.frombuffer(raw, dtype=np.int16)
                rms = float(np.sqrt(np.mean(pcm.astype(np.float32) ** 2)))

                # ── Clap detection ────────────────────────────────────────
                if rms >= CLAP_THRESHOLD and not in_clap:
                    in_clap = True
                    now = time.time()
                    if now - self._last_activation < CLAP_COOLDOWN:
                        pass
                    elif last_clap_at and CLAP_MIN_GAP < (now - last_clap_at) < CLAP_MAX_GAP:
                        self._last_activation = now
                        print("[wake word] Double clap detected!")
                        return ("clap", "")
                    else:
                        last_clap_at = now
                elif rms < CLAP_THRESHOLD * 0.4:
                    in_clap = False

                # ── Wake word detection ───────────────────────────────────
                scores = self._model.predict(pcm)
                score  = scores.get("hey_jarvis", 0.0)
                if score >= THRESHOLD:
                    self._last_activation = time.time()
                    print(f"[wake word] 'Hey Jarvis' detected! (confidence={score:.2f})")
                    return ("wake_word", "")

        finally:
            stream.stop_stream()
            stream.close()

    def close(self):
        self._audio.terminate()
