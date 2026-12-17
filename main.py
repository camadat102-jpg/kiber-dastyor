import re
import sys
import time
import threading
from config import BASE_DIR
import memory_module
import ollama_client
from system_control import stats, open_app, close_app, timer, backup_project, find_file
from vision_module import screenshot, image_b64
from telegram_module import send_document, send_photo, poll_updates
from task_executor import run_agent, search_web

SYSTEM_CHAT = (
    "Sen KIBER DASTYOR — Windows uchun lokal AI yordamchisan. "
    "O'zbek tilida qisqa, aniq va amaliy javob ber. Xavfli buyruqlarni bajarma."
)

def handle(text):
    text = text.strip()
    low = text.lower()
    if low in {"stop", "to'xta", "chiq"}:
        return "__STOP__"
    if low in {"uxla", "xotirani bo'shat"}:
        ollama_client.unload_all()
        return "Uyqu rejimi — Ollama modellari bo'shatildi"
    if low in {"tizim holati", "cpu", "ram"}:
        return stats()
    if re.search(r"\b(notepad|calculator|chrome)\b.*\boch\b", low):
        name = "notepad" if "notepad" in low else ("calculator" if "calculator" in low else "chrome")
        return open_app(name)
    if re.search(r"\b(notepad|calculator|chrome)\b.*\b(yop|close)\b", low):
        name = "notepad" if "notepad" in low else ("calculator" if "calculator" in low else "chrome")
        return close_app(name)
    if low.startswith("skrinshot") or "ekran" in low:
        path = screenshot()
        if "tahlil" in low:
            try:
                prompt = "Ekranda nima ko'rinyapti? O'zbek tilida qisqa tahlil qil."
                return ollama_client.vision(prompt, image_b64(path))
            except Exception as exc:
                return f"Skrinshot yaratildi: {path}\nVision xato: {exc}"
        return f"Skrinshot: {path}"
    if low.startswith(("qidir ", "search ", "izla ")):
        query = re.sub(r"^(qidir|search|izla)\s*", "", text, flags=re.I)
        return search_web(query)
    if low.startswith("taymer ") or low.startswith("timer "):
        match = re.search(r"(\d+)", low)
        if not match:
            return "Sekund miqdorini kiriting: taymer 30 sekund dam"
        return timer(int(match.group(1)))
    if low.startswith("eslatma") or low.startswith("note"):
        note = re.sub(r"^(eslatma|note)\s*", "", text, flags=re.I)
        memory_module.add_note(note)
        return "Eslatma saqlandi"
    if low == "zahira" or low == "backup":
        return f"Zahira: {backup_project()}"
    if low.startswith("top ") or low.startswith("find "):
        name = re.sub(r"^(top|find)\s*", "", text, flags=re.I)
        matches = find_file(name)
        return "\n".join(matches) if matches else "Fayl topilmadi"
    if low.startswith("telegram file "):
        path = text[len("telegram file "):].strip()
        try:
            return send_document(path)
        except Exception as exc:
            return f"Xato: {exc}"
    if low.startswith("telegram photo "):
        path = text[len("telegram photo "):].strip()
        try:
            return send_photo(path)
        except Exception as exc:
            return f"Xato: {exc}"
    if re.search(r"\b(yarat|tuz|loyiha|hisobot)\b", low):
        return run_agent(text)
    try:
        return ollama_client.chat([
            {"role": "system", "content": SYSTEM_CHAT},
            {"role": "user", "content": text},
        ])
    except Exception as exc:
        return f"Ollama bilan aloqa yo'q: {exc}"

def main():
    memory_module.init_db()
    telegram_thread = threading.Thread(
        target=lambda: poll_updates(handle),
        name="telegram-poller",
        daemon=True,
    )
    telegram_thread.start()
    print("KIBER DASTYOR tayyor. chiqish uchun 'stop' deb yozing.")
    try:
        while True:
            text = input(">>> ").strip()
            if not text:
                continue
            memory_module.add_history("user", text)
            answer = handle(text)
            print(answer)
            memory_module.add_history("assistant", str(answer))
            if answer == "__STOP__":
                break
    except EOFError:
        print("PowerShell/terminal stdin mavjud emas. osstp bilan to'xtating.")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nTo'xtatildi.")
    finally:
        ollama_client.unload_all()

if __name__ == "__main__":
    main()
