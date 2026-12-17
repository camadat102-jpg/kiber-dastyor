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

def send_message(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_ALLOWED_USER_ID:
        raise RuntimeError("TELEGRAM_BOT_TOKEN yoki TELEGRAM_ALLOWED_USER_ID sozlanmagan")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    response = requests.post(url, data={
        "chat_id": TELEGRAM_ALLOWED_USER_ID,
        "text": str(text)[:4000],
    }, timeout=60)
    response.raise_for_status()
    return "Xabar yuborildi"

def poll_updates(handler):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_ALLOWED_USER_ID:
        raise RuntimeError("TELEGRAM bot sozlamalari .env da topilmadi")
    offset = 0
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    while True:
        try:
            response = requests.get(url, params={
                "offset": offset,
                "timeout": 20,
                "allowed_updates": ["message"],
            }, timeout=30)
            response.raise_for_status()
            data = response.json()
            if not data.get("ok"):
                continue
            for update in data.get("result", []):
                offset = max(offset, int(update["update_id"]) + 1)
                message = update.get("message") or {}
                chat_id = str(message.get("chat", {}).get("id", ""))
                if chat_id != str(TELEGRAM_ALLOWED_USER_ID):
                    continue
                text = str(message.get("text", "")).strip()
                if not text:
                    continue
                if text == "/start":
                    send_message("KIBER DASTYOR tayyor. Buyruq yoki savol yuboring.")
                    continue
                try:
                    answer = handler(text)
                    if answer != "__STOP__":
                        send_message(answer)
                except Exception as exc:
                    send_message(f"Xato: {exc}")
        except requests.Timeout:
            continue
        except Exception:
            continue
