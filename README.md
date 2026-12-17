# KIBER DASTYOR

Windows 10/11 uchun 100% lokal ishlaydigan AI agent.

## Tez boshlash

1. Python 3.11 va Ollama o'rnating.
2. `setup.bat` ni ishga tushirib Telegram maxfiy qiymatlarini kiriting.
3. Kerakli modellarni yuklang:
   ```bat
   ollama pull qwen2.5:7b
   ollama pull gemma3:4b
   ```
4. `start.bat` ni ishga tushiring.

## Xavfsizlik

`.env`, `memory.db`, virtual environment va local backup fayllari gitga qo'shilmaydi.
Telegram tokeni faqat lokal `.env`da saqlanadi.
