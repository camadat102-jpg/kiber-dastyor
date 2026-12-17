import json
import re
from pathlib import Path
from ddgs import DDGS
from ollama_client import chat
from config import BASE_DIR, MAX_STEPS, AGENT_MODEL

def safe_path(relative):
    requested = (BASE_DIR / relative).resolve()
    requested.relative_to(BASE_DIR.resolve())
    return requested

def search_web(query):
    with DDGS() as search:
        results = list(search.text(query, max_results=5))
    return "\n".join(f"- {item['title']}: {item['href']}" for item in results)

def run_agent(task):
    system = (
        "Sen KIBER DASTYOR agentsisan. Har javobda faqat TOOL yoki DONE formatini "
        "qo'lla. Mavjud vositalar: list_dir, read_file, write_file, edit_file, "
        "search_web, run_command, save_report. Xavfli buyruqlar taqiqlangan."
    )
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": task}]
    for _ in range(MAX_STEPS):
        reply = chat(messages, model=AGENT_MODEL)
        tool_match = re.search(
            r"TOOL:\s*([A-Za-z_][\w]*)\s*\n\s*ARGS:\s*(\{.*?\})(?:\s*$|\s*\n)",
            reply,
            re.S,
        )
        if "DONE" in reply:
            return reply.split("JAVOB:", 1)[-1].strip() if "JAVOB:" in reply else reply
        if not tool_match:
            return reply

        tool, args_text = tool_match.groups()
        try:
            args = json.loads(args_text)
            if tool == "list_dir":
                output = "\n".join(str(p.relative_to(BASE_DIR)) for p in safe_path(args.get("path", ".")).iterdir())
            elif tool == "read_file":
                output = safe_path(args["path"]).read_text("utf-8", errors="replace")[:5000]
            elif tool == "write_file":
                path = safe_path(args["path"])
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(args["content"], encoding="utf-8")
                output = f"Yozildi: {path.name}"
            elif tool == "edit_file":
                path = safe_path(args["path"])
                text = path.read_text("utf-8")
                path.write_text(text.replace(args["old"], args["new"], 1), encoding="utf-8")
                output = f"Tahrirlandi: {path.name}"
            elif tool == "search_web":
                output = search_web(args["query"])
            elif tool == "save_report":
                reports = BASE_DIR / "reports"
                reports.mkdir(parents=True, exist_ok=True)
                path = reports / args["path"]
                path.write_text(args["content"], encoding="utf-8")
                output = f"Hisobot: {path}"
            elif tool == "run_command":
                output = "Xavfli yoki tasdiqlanmagan terminal buyrug'i rad etildi"
            else:
                output = f"Noma'lum vosita: {tool}"
        except Exception as exc:
            output = f"Xato: {exc}"
        messages.append({"role": "assistant", "content": reply})
        messages.append({"role": "user", "content": f"NATIJА:\n{output}"})
    return "Vazifa maksimal qadam chegarasiga yetdi."
