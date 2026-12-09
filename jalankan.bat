@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title RIMPANG - Server

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment belum ada. Jalankan setup.bat terlebih dahulu.
    echo.
    pause
    exit /b 1
)

echo ==================================================
echo   RIMPANG berjalan di http://127.0.0.1:8000
echo   Tutup jendela ini atau tekan Ctrl+C untuk berhenti
echo ==================================================
echo.

start "" /min cmd /c "timeout /t 5 /nobreak >nul & start http://127.0.0.1:8000"

cd backend
"..\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
echo.
pause
