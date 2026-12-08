"""Configuración WSGI para PythonAnywhere.

Copiar TODO el contenido de este archivo en el archivo WSGI que genera
PythonAnywhere:

    /var/www/USUARIO_pythonanywhere_com_wsgi.py

El script ``deploy/pythonanywhere.sh`` clona el proyecto en
``~/farmacia_aduviri_s.a`` y crea el entorno virtual en
``~/.virtualenvs/farmacia-venv``. Si usaste otras rutas, ajústalas aquí.

Nota: además de declarar el virtualenv en la pestaña Web, se agrega su
``site-packages`` a ``sys.path``. Esto evita el error
``ModuleNotFoundError: No module named 'flask_ninja'`` cuando PythonAnywhere
no activa el entorno virtual al recargar la aplicación.
"""
from __future__ import annotations

import glob
import os
import sys

PROJECT_DIR = os.path.expanduser("~/farmacia_aduviri_s.a")
VENV_DIR = os.path.expanduser("~/.virtualenvs/farmacia-venv")

paths = [PROJECT_DIR]
paths += glob.glob(os.path.join(VENV_DIR, "lib", "python*", "site-packages"))
paths += glob.glob(os.path.join(VENV_DIR, "lib64", "python*", "site-packages"))

for path in paths:
    if path not in sys.path:
        sys.path.insert(0, path)

os.chdir(PROJECT_DIR)

# Carga SECRET_KEY y demás variables desde el .env privado del servidor.
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(PROJECT_DIR, ".env"))

from farmacia import create_app  # noqa: E402

# PythonAnywhere busca una variable llamada ``application``.
application = create_app()
