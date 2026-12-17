import asyncio
import gc
import tempfile
from pathlib import Path
import edge_tts

_whisper = None

def load_whisper():
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel("small", device="cpu", compute_type="int8")
    return _whisper

def unload_whisper():
    global _whisper
    _whisper = None
    gc.collect()

def transcribe_file(path):
    model = load_whisper()
    segments, _ = model.transcribe(str(path), language="uz", beam_size=5)
    return " ".join(segment.text.strip() for segment in segments).strip()

async def _speak(text, voice):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(Path(tempfile.gettempdir()) / "kiber_tts.mp4"))

def speak(text, voice="uz-UZ-SardorNeural"):
    asyncio.run(_speak(text, voice))
