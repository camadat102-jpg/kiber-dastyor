@echo off
setlocal
cd /d "%~dp0"

where ollama >nul 2>nul
if errorlevel 1 (
    echo Ollama topilmadi. https://ollama.com/download/windows sahifasidan o'rnating.
    pause
    exit /b 1
)

if not exist ".env" (
    echo Birinchi .env sozlamasini yaratish uchun setup.bat ni ishga tushiring.
    pause
    exit /b 1
)

if not exist "venv\Scripts\python.exe" (
    py -3.11 -m venv venv
)
call venv\Scripts\activate.bat
python -m pip install --quiet python-dotenv -r requirements.txt

ollama list >nul 2>nul
if errorlevel 1 (
    start "" ollama serve
    timeout /t 3 /nobreak >nul
)

python main.py
pause
