import numpy as np
import whisper
from config import WHISPER_MODEL, SAMPLE_RATE


class Transcriber:
    def __init__(self):
        print(f"[stt] Loading Whisper model '{WHISPER_MODEL}'...")
        self._model = whisper.load_model(WHISPER_MODEL)

    def transcribe(self, audio_bytes: bytes) -> str:
        """Transcribe raw PCM bytes (int16, 16kHz) and return text."""
        audio = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        result = self._model.transcribe(audio, language="en", fp16=False)
        text = result["text"].strip()
        print(f"[stt] Transcribed: '{text}'")
        return text
