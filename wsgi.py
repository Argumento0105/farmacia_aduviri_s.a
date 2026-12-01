"""Entrada WSGI para producción (gunicorn, waitress, etc.)."""
from farmacia import create_app

app = create_app()
