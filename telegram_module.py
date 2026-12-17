from pathlib import Path
import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_USER_ID

def send_document(path, caption=""):
    path = Path(path)
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_ALLOWED_USER_ID:
        raise RuntimeError("TELEGRAM_BOT_TOKEN yoki TELEGRAM_ALLOWED_USER_ID sozlanmagan")
    if not path.is_file():
        raise FileNotFoundError(f"Fayl topilmadi: {path}")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendDocument"
    with path.open("rb") as stream:
        response = requests.post(url, data={
            "chat_id": TELEGRAM_ALLOWED_USER_ID,
            "caption": caption,
        }, files={"document": stream}, timeout=60)
    response.raise_for_status()
    return "Fayl yuborildi"

def send_photo(path, caption=""):
    path = Path(path)
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_ALLOWED_USER_ID:
        raise RuntimeError("TELEGRAM_BOT_TOKEN yoki TELEGRAM_ALLOWED_USER_ID sozlanmagan")
    if not path.is_file():
        raise FileNotFoundError(f"Fayl topilmadi: {path}")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    with path.open("rb") as stream:
        response = requests.post(url, data={
            "chat_id": TELEGRAM_ALLOWED_USER_ID,
            "caption": caption,
        }, files={"photo": stream}, timeout=60)
    response.raise_for_status()
    return "Skrinshot yuborildi"
