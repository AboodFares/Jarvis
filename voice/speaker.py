import subprocess

import pyaudio
from elevenlabs.client import ElevenLabs
from config import ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID

_SAMPLE_RATE = 24000
_CHANNELS = 1
_CHUNK = 4096


class Speaker:
    def __init__(self):
        self._client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
        self._pa = pyaudio.PyAudio()

    def play_file(self, path: str):
        print(f"[jarvis] playing file: {path}")
        subprocess.run(["afplay", path], check=False)

    def say(self, text: str):
        print(f"[jarvis] {text}")
        try:
            audio_iter = self._client.text_to_speech.stream(
                voice_id=ELEVENLABS_VOICE_ID,
                text=text,
                model_id="eleven_flash_v2_5",
                output_format="pcm_24000",
            )
            stream = self._pa.open(
                format=pyaudio.paInt16,
                channels=_CHANNELS,
                rate=_SAMPLE_RATE,
                output=True,
            )
            try:
                for chunk in audio_iter:
                    if chunk:
                        stream.write(chunk)
            finally:
                stream.stop_stream()
                stream.close()
        except Exception as e:
            print(f"[speaker] ElevenLabs error: {e} — falling back to say")
            subprocess.run(["say", text], check=False)

    def close(self):
        self._pa.terminate()
