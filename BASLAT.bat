@echo off
chcp 65001 > nul
cd /d "%~dp0"

:: ── Zaten çalışıyor mu? ────────────────────────────────────────────────────
netstat -ano | findstr ":8520 " | findstr LISTENING > nul 2>&1
if not errorlevel 1 (
    echo Platform zaten calisiyor. Pencereyi on plana getiriliyor...
    start "" "http://localhost:8520"
    exit /b
)

:: ── Venv kontrolü ──────────────────────────────────────────────────────────
if not exist ".venv\Scripts\pythonw.exe" (
    echo Ortam ilk kez kuruluyor, lutfen bekle ^(1-2 dakika^)...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    python -m pip install --upgrade pip --quiet
    pip install -r requirements.txt --quiet
    echo Kurulum tamamlandi!
    echo.
) else (
    call .venv\Scripts\activate.bat
)

:: ── pywebview kontrol ──────────────────────────────────────────────────────
.venv\Scripts\python.exe -c "import webview" 2>nul
if errorlevel 1 (
    echo pywebview kuruluyor...
    .venv\Scripts\pip.exe install pywebview --quiet
)

:: ── Başlat (konsol göstermez) ──────────────────────────────────────────────
start "" .venv\Scripts\pythonw.exe launcher.py
