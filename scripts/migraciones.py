"""Aplica las migraciones de Alembic usando la conexión directa de Neon.

Neon entrega dos cadenas equivalentes:

- ``DATABASE_URL``           -> pasa por el pooler (PgBouncer, modo transacción).
- ``DATABASE_URL_UNPOOLED``  -> conexión directa, obligatoria para migraciones,
                                ``pg_dump`` y cualquier operación de sesión.

Este script usa la directa si existe y, si no, cae en ``DATABASE_URL``.

Uso:
    python scripts/migraciones.py            # aplica todas las migraciones
    python scripts/migraciones.py --revision # muestra la versión actual
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402
from flask_migrate import current, upgrade  # noqa: E402

from farmacia import create_app  # noqa: E402

load_dotenv(ROOT / ".env")

# Debe ocurrir antes de crear la app: create_app() lee DATABASE_URL.
directa = (os.getenv("DATABASE_URL_UNPOOLED") or "").strip()
if directa:
    os.environ["DATABASE_URL"] = directa

try:
    app = create_app()
except Exception as exc:  # noqa: BLE001 - queremos un mensaje legible en Render
    print(f"\n[ERROR] No se pudo iniciar la aplicación: {exc}\n")
    raise SystemExit(1) from exc


def main() -> int:
    parser = argparse.ArgumentParser(description="Migraciones con conexion directa")
    parser.add_argument(
        "--revision",
        action="store_true",
        help="Solo muestra la revision aplicada en la base",
    )
    args = parser.parse_args()

    destino = app.config["SQLALCHEMY_DATABASE_URI"]
    print(f"Base de datos : {destino.split('@')[-1]}")
    print(f"Conexion      : {'directa' if '-pooler' not in destino else 'pooler'}")

    with app.app_context():
        if args.revision:
            current(directory=str(ROOT / "migrations"))
        else:
            upgrade(directory=str(ROOT / "migrations"))
            print("\nMigraciones aplicadas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
