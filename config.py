import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-6"

# Audio
SAMPLE_RATE = 16000
RECORD_CHUNK = 1024
SILENCE_THRESHOLD = 500    # RMS energy cutoff
SILENCE_TIMEOUT = 2.0      # seconds of silence to stop recording
MAX_RECORD_SECONDS = 15

# Whisper
WHISPER_MODEL = "base"

# ElevenLabs voice
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "")

# Weather defaults (used when user doesn't specify a city)
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "London")
DEFAULT_LAT = float(os.getenv("DEFAULT_LAT", "51.5074"))
DEFAULT_LON = float(os.getenv("DEFAULT_LON", "-0.1278"))
