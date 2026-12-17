from pathlib import Path
import zipfile

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "kiber-dastyor.zip"
EXCLUDED = {".env", "memory.db", "venv", "__pycache__", "backups", "screenshots", ".git"}

with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in BASE.rglob("*"):
        if path.is_file() and not any(part in EXCLUDED for part in path.parts):
            archive.write(path, path.relative_to(BASE))
print(OUTPUT)
