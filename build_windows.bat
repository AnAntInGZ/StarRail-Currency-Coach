@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
py -3.11 -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --name StarRail-Currency-Coach --add-data "data;data" --collect-all rapidocr --collect-all onnxruntime run_client.py
if errorlevel 1 exit /b 1
echo 构建完成：dist\StarRail-Currency-Coach\StarRail-Currency-Coach.exe
