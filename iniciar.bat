@echo off
title Aduviri Farmacia
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo No existe el entorno virtual. Ejecuta primero instalar.bat
    pause
    exit /b 1
)

start "" http://127.0.0.1:5000
".venv\Scripts\python.exe" serve.py
pause
