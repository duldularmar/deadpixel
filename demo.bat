@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    python -m venv .venv || goto failed
)
if not exist .venv\installed (
    .venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
    echo ready>.venv\installed
)
if "%~1"=="" (
    .venv\Scripts\python.exe deadpixel.py || goto failed
    exit /b
)
.venv\Scripts\python.exe deadpixel.py --green %* || goto failed
pause
exit /b
:failed
pause
exit /b 1
