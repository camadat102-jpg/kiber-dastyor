from getpass import getpass
from pathlib import Path

BASE = Path(__file__).resolve().parent
ENV = BASE / ".env"

def ask(label, default=""):
    value = input(f"{label}" + (f" [{default}]" if default else "") + ": ").strip()
    return value or default

print("KIBER DASTYOR sozlamalari")
ollama = ask("Ollama host", "http://127.0.0.1:11434")
chat = ask("Chat modeli", "gemma3:12b")
agent = ask("Agent modeli", "gemma3:12b")
vision = ask("Vision modeli", "gemma3:4b")
keep = ask("Keep alive", "5m")
token = getpass("Telegram bot token (bo'sh qoldirish mumkin): ").strip()
allowed = ask("Telegram allowed user ID", "")
tg_api_id = ask("Telegram API ID", "")
tg_api_hash = getpass("Telegram API HASH (bo'sh qoldirish mumkin): ").strip()

ENV.write_text(
    "\n".join([
        f"OLLAMA_HOST={ollama}",
        f"CHAT_MODEL={chat}",
        f"AGENT_MODEL={agent}",
        f"VISION_MODEL={vision}",
        f"KEEP_ALIVE={keep}",
        "MAX_STEPS=8",
        f"TELEGRAM_BOT_TOKEN={token}",
        f"TELEGRAM_ALLOWED_USER_ID={allowed}",
        f"TG_API_ID={tg_api_id}",
        f"TG_API_HASH={tg_api_hash}",
        "",
    ]),
    encoding="utf-8",
)
print(f"Sozlamalar saqlandi: {ENV}")
