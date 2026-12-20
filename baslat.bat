@echo off
chcp 65001 >nul
cd /d "%~dp0"
net session >nul 2>&1
if %errorlevel% neq 0 (
  echo Kisayol tuslarinin oyun icinde calismasi icin yonetici olarak aciliyor...
  powershell -Command "Start-Process '%~f0' -Verb RunAs"
  exit /b
)
if not exist ".venv\Scripts\python.exe" (
  echo Ilk kurulum yapiliyor, birkac dakika surebilir...
  python -m venv .venv || (echo Python bulunamadi. python.org adresinden Python 3.10+ kurun ve "Add to PATH" secin. & pause & exit /b)
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
)
echo Paketler kontrol ediliyor...
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt || (pause & exit /b)
".venv\Scripts\python.exe" ekran_cevirmen.py
pause
