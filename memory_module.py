import sqlite3
import threading
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "memory.db"
_lock = threading.Lock()

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with _lock, _connect() as db:
        db.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, role TEXT, content TEXT, created_at TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, content TEXT, created_at TEXT)")

def add_history(role, content):
    init_db()
    with _lock, _connect() as db:
        db.execute("INSERT INTO history(role, content, created_at) VALUES (?, ?, ?)",
                   (role, content, datetime.now().isoformat(timespec="seconds")))

def add_note(content):
    init_db()
    with _lock, _connect() as db:
        db.execute("INSERT INTO notes(content, created_at) VALUES (?, ?)",
                   (content, datetime.now().isoformat(timespec="seconds")))

def search_notes(query):
    init_db()
    with _lock, _connect() as db:
        return [row[0] for row in db.execute(
            "SELECT content FROM notes WHERE content LIKE ? ORDER BY id DESC LIMIT 20",
            (f"%{query}%",))]
