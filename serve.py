"""Servidor nativo de Windows (waitress) para Aduviri Farmacia."""
from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

from waitress import serve  # noqa: E402

from farmacia import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    print(f"Aduviri Farmacia en http://{host}:{port}")
    serve(app, host=host, port=port, threads=8)
