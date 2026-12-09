@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title RIMPANG - Setup

echo ==================================================
echo   RIMPANG - Setup (virtual environment dan paket)
echo ==================================================
echo.

set "PYCMD="
for %%V in (3.13 3.12 3.11) do (
    if not defined PYCMD (
        py -%%V -c "import sys" >nul 2>&1
        if not errorlevel 1 set "PYCMD=py -%%V"
    )
)
if not defined PYCMD (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>&1
    if not errorlevel 1 set "PYCMD=python"
)
if not defined PYCMD goto :tanpa_python

echo Python yang dipakai: %PYCMD%
%PYCMD% --version
echo.

if exist ".venv\Scripts\python.exe" goto :pasang_paket
echo [1/3] Membuat virtual environment .venv ...
%PYCMD% -m venv .venv
if errorlevel 1 goto :gagal

:pasang_paket
echo [2/3] Memasang paket, mohon tunggu 3-10 menit tergantung koneksi ...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
".venv\Scripts\python.exe" -m pip install --only-binary=:all: -r requirements.txt -c constraints.txt
if errorlevel 1 goto :gagal

echo.
echo [3/3] Memeriksa aplikasi ...
pushd backend
"..\.venv\Scripts\python.exe" -c "import app.data as d; d.muat_data_default(); import app.clustering, app.regresi; print('Data dan modul OK')"
set "HASIL=%errorlevel%"
popd
if not "%HASIL%"=="0" goto :gagal

echo.
echo SETUP SELESAI. Jalankan aplikasi dengan klik dua kali jalankan.bat
echo.
pause
exit /b 0

:tanpa_python
echo Python 3.11 atau lebih baru tidak ditemukan.
echo Pasang Python 3.13 dari https://www.python.org/downloads/windows/
echo Centang "Add python.exe to PATH" saat instalasi, lalu jalankan setup.bat lagi.
echo.
pause
exit /b 1

:gagal
echo.
echo SETUP GAGAL. Periksa pesan kesalahan di atas dan pastikan koneksi internet aktif.
echo.
pause
exit /b 1
