import asyncio
import base64
import json

import pyaudio
import websockets

from config import OPENAI_API_KEY, SAMPLE_RATE, RECORD_CHUNK, MAX_RECORD_SECONDS

REALTIME_WS = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview"


class AudioRecorder:
    def __init__(self):
        self._audio = pyaudio.PyAudio()

    def record(self) -> str:
        """Stream mic audio to OpenAI Realtime API and return transcribed text."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(self._stream())
            finally:
                loop.close()
        except Exception as e:
            print(f"[recorder] Error: {e}")
            return ""

    async def _stream(self) -> str:
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "OpenAI-Beta": "realtime=v1",
        }

        async with websockets.connect(REALTIME_WS, additional_headers=headers) as ws:
            await ws.send(json.dumps({
                "type": "session.update",
                "session": {
                    "input_audio_format": "pcm16",
                    "input_audio_transcription": {"model": "whisper-1"},
                    "turn_detection": {
                        "type": "server_vad",
                        "threshold": 0.5,
                        "prefix_padding_ms": 300,
                        "silence_duration_ms": 700,
                        "create_response": False,
                    },
                },
            }))

            # Wait for session to be ready
            while True:
                msg = json.loads(await ws.recv())
                if msg["type"] in ("session.created", "session.updated"):
                    break
                if msg["type"] == "error":
                    print(f"[recorder] Session error: {msg}")
                    return ""

            stop   = asyncio.Event()
            result = [""]

            stream = self._audio.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=SAMPLE_RATE,
                input=True,
                frames_per_buffer=RECORD_CHUNK,
            )
            print("[recorder] Streaming — speak now...")

            async def _send():
                try:
                    while not stop.is_set():
                        chunk = stream.read(RECORD_CHUNK, exception_on_overflow=False)
                        await ws.send(json.dumps({
                            "type": "input_audio_buffer.append",
                            "audio": base64.b64encode(chunk).decode(),
                        }))
                        await asyncio.sleep(0)
                except Exception:
                    pass

            async def _recv():
                async for raw in ws:
                    ev = json.loads(raw)
                    t  = ev.get("type", "")
                    if t == "conversation.item.input_audio_transcription.completed":
                        result[0] = ev.get("transcript", "").strip()
                        stop.set()
                        return
                    if t == "error":
                        print(f"[recorder] API error: {ev}")
                        stop.set()
                        return

            send_task = asyncio.create_task(_send())
            recv_task = asyncio.create_task(_recv())

            try:
                await asyncio.wait_for(recv_task, timeout=MAX_RECORD_SECONDS)
            except asyncio.TimeoutError:
                print("[recorder] Timeout — no speech detected.")
            finally:
                stop.set()
                send_task.cancel()
                try:
                    await send_task
                except asyncio.CancelledError:
                    pass
                stream.stop_stream()
                stream.close()

            return result[0]

    def close(self):
        self._audio.terminate()
