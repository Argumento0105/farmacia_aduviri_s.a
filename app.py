"""Arranque simple: python app.py

Si lo ejecutas con el Python global (sin las dependencias instaladas),
este archivo se re-lanza automáticamente usando el entorno .venv del proyecto.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _venv_python() -> Path | None:
    if os.name == "nt":
        candidate = BASE_DIR / ".venv" / "Scripts" / "python.exe"
    else:
        candidate = BASE_DIR / ".venv" / "bin" / "python"
    return candidate if candidate.exists() else None


def _ensure_venv() -> None:
    """Re-lanza con el Python del .venv si al actual le faltan dependencias."""
    if os.environ.get("FARMACIA_VENV") == "1":
        return

    venv_python = _venv_python()
    if venv_python is None or venv_python.resolve() == Path(sys.executable).resolve():
        return

    try:
        import flask_ninja  # noqa: F401
    except ImportError:
        os.environ["FARMACIA_VENV"] = "1"
        os.execv(str(venv_python), [str(venv_python), str(Path(__file__).resolve()), *sys.argv[1:]])


_ensure_venv()

from dotenv import load_dotenv  # noqa: E402

load_dotenv(BASE_DIR / ".env")

from farmacia import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    app.run(host=host, port=port, debug=True)
