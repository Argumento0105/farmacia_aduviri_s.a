@echo off
title Instalar Aduviri Farmacia
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
    echo Instala Python 3.12 o superior desde https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    py -3.13 -m venv .venv || py -3.12 -m venv .venv || py -3 -m venv .venv
)

".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt

if not exist ".env" copy ".env.example" ".env" >nul

".venv\Scripts\flask.exe" --app run.py db upgrade
".venv\Scripts\flask.exe" --app run.py seed
".venv\Scripts\flask.exe" --app run.py seed-extra

echo.
echo Listo. Abre iniciar.bat para levantar la tienda.
pause
