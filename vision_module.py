import base64
from datetime import datetime
from pathlib import Path
import mss
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent

def screenshot(prefix="screenshot"):
    folder = BASE_DIR / "screenshots"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = folder / f"{prefix}_{stamp}.png"
    with mss.mss() as capture:
        monitor = capture.monitors[1]
        image = capture.grab(monitor)
        Image.frombytes("RGB", image.size, image.bgra, "raw", "BGRX").save(path)
    return path

def image_b64(path):
    data = Path(path).read_bytes()
    return base64.b64encode(data).decode("ascii")
