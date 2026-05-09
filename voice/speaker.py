import subprocess
import tempfile
import os
from elevenlabs.client import ElevenLabs
from config import ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID


class Speaker:
    def __init__(self):
        self._client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

    def play_file(self, path: str):
        """Play a pre-recorded audio/video file directly via afplay."""
        print(f"[jarvis] playing file: {path}")
        subprocess.run(["afplay", path], check=False)

    def say(self, text: str):
        print(f"[jarvis] {text}")
        tmp = None
        try:
            audio = self._client.text_to_speech.convert(
                voice_id=ELEVENLABS_VOICE_ID,
                text=text,
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128",
            )
            tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
            for chunk in audio:
                tmp.write(chunk)
            tmp.close()
            subprocess.run(["afplay", tmp.name], check=False)
        except Exception as e:
            print(f"[speaker] ElevenLabs error: {e} — falling back to say")
            subprocess.run(["say", text], check=False)
        finally:
            if tmp is not None:
                try:
                    os.remove(tmp.name)
                except Exception:
                    pass
