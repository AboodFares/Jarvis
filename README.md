# Jarvis — Voice-Activated AI Assistant for macOS

A real-time, voice-activated AI assistant inspired by Iron Man's J.A.R.V.I.S., built for macOS. Combines wake-word detection, speech recognition, Claude AI, and a full-screen HUD dashboard into a single always-on desktop assistant.

---

## Demo

> Double-clap → full-screen HUD appears with live weather, calendar, stocks, and system stats.
> Say "Hey Jarvis" → speak a command → Jarvis responds with an AI-generated voice.

*(Add a screen recording GIF here)*

---

## Features

- **Double-clap activation** — no button press needed; RMS spike detection triggers the HUD
- **Wake word detection** — say "Hey Jarvis" using on-device Whisper (tiny model, runs locally)
- **Full-screen Iron Man HUD** — live dashboard showing:
  - Weather (Open-Meteo, no API key needed)
  - macOS Calendar events via AppleScript
  - Stock prices (AAPL, TSLA, NVDA, BTC) via yfinance
  - CPU, RAM, and battery via psutil
  - Notion recent pages (optional)
- **Claude AI brain** — powered by Claude Sonnet with tool use
- **Conversation memory** — remembers the last 10 exchanges in a session
- **ElevenLabs voice** — speaks responses in the Jarvis voice from Iron Man
- **Spotify control** — play, pause, next, previous, or search by song name
- **macOS integrations** — opens apps, searches the web, fetches weather, reads files
- **Menu bar app** — status icon changes color per state (sleeping/listening/thinking/speaking)
- **Floating overlay** — semi-transparent status panel always visible in the corner

---

## Architecture

```
Double clap / "Hey Jarvis"
        │
        ▼
  WakeWordDetector          ← Whisper tiny + RMS clap detection (wake_word/)
        │
        ▼
  AudioRecorder             ← PyAudio, silence-detection VAD (audio/)
        │
        ▼
  Transcriber               ← Whisper base, numpy float32 (stt/)
        │
        ▼
  JarvisAgent               ← Claude Sonnet + tool use + memory (brain/)
        │
        ▼
  Speaker                   ← ElevenLabs TTS → afplay (voice/)
        │
  ┌─────┴──────┐
  │            │
HUD overlay  Menu bar       ← pywebview subprocess + rumps + NSPanel (ui/, dashboard/)
```

---

## Setup

### 1. Clone and create environment

```bash
git clone https://github.com/AboodFares/Jarvis.git
cd Jarvis
python3 -m venv venv
source venv/bin/activate
pip install anthropic elevenlabs openai-whisper pyaudio psutil requests \
            yfinance pywebview rumps Pillow pyobjc-framework-Cocoa python-dotenv
```

### 2. Install system dependencies

```bash
brew install portaudio ffmpeg
```

### 3. Configure `.env`

```env
ANTHROPIC_API_KEY=your_key_here
ELEVENLABS_API_KEY=your_key_here
ELEVENLABS_VOICE_ID=wDsJlOXPqcvIUKdLXjDs   # Jarvis voice

# Your location (for weather)
DEFAULT_CITY=Montreal
DEFAULT_LAT=45.5017
DEFAULT_LON=-73.5673

# Optional
NOTION_API_KEY=your_key_here
```

### 4. Run

```bash
cd /path/to/Jarvis
venv/bin/python main.py
```

---

## Usage

| Trigger | Action |
|---|---|
| Double clap | Opens full-screen HUD silently |
| "Hey Jarvis" | Activates voice command mode |
| Menu bar → Wake Jarvis | Activates voice command mode |
| Menu bar → Quit Jarvis | Exits |

| Voice Command | What it does |
|---|---|
| "Open Chrome" | Opens any macOS app |
| "Search for X" | Opens Google search |
| "What's the weather in Tokyo?" | Live weather via Open-Meteo |
| "What time is it?" | Current date and time |
| "Play Blinding Lights" | Searches and plays on Spotify |
| "Pause / Next / Previous" | Controls Spotify playback |
| "Who are you?" | Plays the Iron Man Jarvis intro clip |
| "Clear memory" | Resets conversation history |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Wake word | OpenAI Whisper (tiny, on-device) |
| Clap detection | PyAudio + NumPy RMS |
| Speech-to-text | OpenAI Whisper (base, on-device) |
| AI brain | Anthropic Claude Sonnet (claude-sonnet-4-6) |
| Text-to-speech | ElevenLabs API |
| HUD | pywebview (standalone subprocess) |
| Menu bar | rumps (AppKit) |
| Overlay | PyObjC NSPanel |
| Calendar | AppleScript via subprocess |
| Weather | Open-Meteo API (no key needed) |
| Stocks | yfinance |
| System stats | psutil |

---

## Configuration

Edit [config.py](config.py) to adjust:

```python
CLAP_THRESHOLD = 2500      # raise if clap triggers too easily
CLAP_MAX_GAP   = 0.9       # max seconds between two claps
SILENCE_TIMEOUT = 2.0      # seconds of silence to stop recording
WHISPER_MODEL  = "base"    # tiny/base/small — speed vs accuracy trade-off
STOCK_TICKERS  = ["AAPL", "TSLA", "NVDA", "BTC-USD"]
```

---

## Requirements

- macOS (tested on macOS 14+, Apple Silicon)
- Python 3.9+
- Microphone access
- Calendar access (for HUD calendar panel)
- Anthropic API key
- ElevenLabs API key (optional — falls back to macOS `say`)
