import numpy as np
import pyaudio
from config import (
    SAMPLE_RATE, RECORD_CHUNK, SILENCE_THRESHOLD,
    SILENCE_TIMEOUT, MAX_RECORD_SECONDS,
)


class AudioRecorder:
    def __init__(self):
        self._audio = pyaudio.PyAudio()

    def record(self) -> bytes:
        """Record until silence and return raw PCM bytes (int16, 16kHz)."""
        stream = self._audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=SAMPLE_RATE,
            input=True,
            frames_per_buffer=RECORD_CHUNK,
        )
        print("[recorder] Recording...")
        frames = []
        silent_chunks = 0
        chunks_per_second = SAMPLE_RATE / RECORD_CHUNK
        silence_limit = int(SILENCE_TIMEOUT * chunks_per_second)
        max_chunks = int(MAX_RECORD_SECONDS * chunks_per_second)

        for _ in range(max_chunks):
            raw = stream.read(RECORD_CHUNK, exception_on_overflow=False)
            frames.append(raw)
            chunk = np.frombuffer(raw, dtype=np.int16)
            rms = int(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))
            if rms < SILENCE_THRESHOLD:
                silent_chunks += 1
                if silent_chunks >= silence_limit:
                    break
            else:
                silent_chunks = 0

        stream.stop_stream()
        stream.close()
        print(f"[recorder] Captured {len(frames)} chunks.")
        return b"".join(frames)

    def close(self):
        self._audio.terminate()
