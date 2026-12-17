import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemma3:12b")
AGENT_MODEL = os.getenv("AGENT_MODEL", "gemma3:12b")
VISION_MODEL = os.getenv("VISION_MODEL", "gemma3:4b")
KEEP_ALIVE = os.getenv("KEEP_ALIVE", "5m")
MAX_STEPS = int(os.getenv("MAX_STEPS", "8"))
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_ALLOWED_USER_ID = os.getenv("TELEGRAM_ALLOWED_USER_ID", "")
TG_API_ID = os.getenv("TG_API_ID", "")
TG_API_HASH = os.getenv("TG_API_HASH", "")
