"""Configuración WSGI para PythonAnywhere.

Copiar TODO el contenido de este archivo en el archivo WSGI que genera
PythonAnywhere:

    /var/www/USUARIO_pythonanywhere_com_wsgi.py

El script ``deploy/pythonanywhere.sh`` clona el proyecto en
``~/farmacia_aduviri_s.a``, por lo que esta configuración funciona sin
cambios. Si usaste otra carpeta, ajusta ``PROJECT_DIR``.
"""
from __future__ import annotations

import os
import sys

# Carpeta raíz del proyecto en PythonAnywhere.
PROJECT_DIR = os.path.expanduser("~/farmacia_aduviri_s.a")

if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

os.chdir(PROJECT_DIR)

# Carga SECRET_KEY y demás variables desde el .env privado del servidor.
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(PROJECT_DIR, ".env"))

from farmacia import create_app  # noqa: E402

# PythonAnywhere busca una variable llamada ``application``.
application = create_app()
