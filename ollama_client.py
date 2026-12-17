import requests
from config import OLLAMA_HOST, CHAT_MODEL, VISION_MODEL, KEEP_ALIVE

def chat(messages, model=None, keep_alive=KEEP_ALIVE):
    payload = {
        "model": model or CHAT_MODEL,
        "messages": messages,
        "stream": False,
        "keep_alive": keep_alive,
    }
    response = requests.post(f"{OLLAMA_HOST}/api/chat", json=payload, timeout=180)
    response.raise_for_status()
    return response.json()["message"]["content"]

def vision(prompt, image_b64, model=None):
    payload = {
        "model": model or VISION_MODEL,
        "prompt": prompt,
        "images": [image_b64],
        "stream": False,
        "keep_alive": KEEP_ALIVE,
    }
    response = requests.post(f"{OLLAMA_HOST}/api/chat", json=payload, timeout=180)
    response.raise_for_status()
    return response.json()["message"]["content"]

def unload_all():
    for model in (CHAT_MODEL, VISION_MODEL):
        try:
            requests.post(f"{OLLAMA_HOST}/api/generate",
                          json={"model": model, "prompt": "", "keep_alive": 0},
                          timeout=10)
        except requests.RequestException:
            pass

def check():
    response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
    response.raise_for_status()
    return [item["name"] for item in response.json().get("models", [])]
