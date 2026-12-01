@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    python -m venv .venv || goto end
    .venv\Scripts\python.exe -m pip install -r requirements.txt || goto end
)
if "%~1"=="" (
    .venv\Scripts\python.exe deadpixel.py
    exit /b
)
.venv\Scripts\python.exe deadpixel.py --green %*
:end
pause
