import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = "gpt-4o"

# Audio
SAMPLE_RATE = 16000
RECORD_CHUNK = 1024
SILENCE_THRESHOLD = 500    # RMS energy cutoff
SILENCE_TIMEOUT = 2.0      # seconds of silence to stop recording
MAX_RECORD_SECONDS = 15

# Whisper
WHISPER_MODEL = "base"

# Clap detection
CLAP_THRESHOLD = 2500   # RMS spike to count as a clap (raise if too sensitive)
CLAP_MIN_GAP   = 0.1    # seconds — ignore if claps are closer than this (echo)
CLAP_MAX_GAP   = 0.9    # seconds — two claps must be within this window

# Notion (optional — leave blank to skip)
NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")

# Stocks — add/remove tickers as you like
STOCK_TICKERS = ["AAPL", "TSLA", "NVDA", "BTC-USD"]

# ElevenLabs voice
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "")

# Weather defaults (used when user doesn't specify a city)
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "London")
DEFAULT_LAT = float(os.getenv("DEFAULT_LAT", "51.5074"))
DEFAULT_LON = float(os.getenv("DEFAULT_LON", "-0.1278"))

# Moodle
MOODLE_URL   = os.getenv("MOODLE_URL", "https://moodle.concordia.ca")
MOODLE_TOKEN = os.getenv("MOODLE_TOKEN", "")
