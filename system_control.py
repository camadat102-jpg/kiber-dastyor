import os
import psutil
import shutil
import subprocess
import threading
import time
import zipfile
from datetime import datetime
from pathlib import Path
from config import BASE_DIR

def stats():
    mem = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=1)
    return f"CPU: {cpu}% | RAM: {mem.percent}% ({mem.used // 1048576}/{mem.total // 1048576} MB)"

def open_app(name):
    aliases = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    }
    target = aliases.get(name.lower(), name)
    subprocess.Popen(target, shell=True)
    return f"{name} ochildi"

def close_app(name):
    terminated = []
    for process in psutil.process_iter(["name"]):
        process_name = (process.info.get("name") or "").lower()
        if name.lower() in process_name:
            process.terminate()
            terminated.append(process.info["name"])
    return f"{name} yopildi" if terminated else f"{name} jarayoni topilmadi"

def timer(seconds):
    def run():
        time.sleep(seconds)
        from voice_module import speak
        speak("Taymer tugadi")
    threading.Thread(target=run, daemon=True).start()
    return f"Taymer {seconds} soniyaga yoqildi"

def backup_project():
    folder = BASE_DIR / "backups"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = folder / f"kiber_dastyor_{stamp}.zip"
    excluded = {".env", "memory.db", "venv", "__pycache__", "backups"}
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in BASE_DIR.rglob("*"):
            if path.is_file() and not any(part in excluded for part in path.parts):
                archive.write(path, path.relative_to(BASE_DIR))
    return str(output)

def find_file(name):
    matches = []
    for path in BASE_DIR.rglob("*"):
        if path.is_file() and name.lower() in path.name.lower():
            matches.append(str(path))
            if len(matches) >= 20:
                break
    return matches
