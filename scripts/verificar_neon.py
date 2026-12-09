"""Comprueba que la base de datos de Neon responde y muestra sus datos.

Uso:
    python scripts/verificar_neon.py

Lee DATABASE_URL_UNPOOLED (o DATABASE_URL) del .env, así que sirve como
diagnóstico antes de desplegar en Render.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402

from farmacia import normalize_database_url  # noqa: E402

load_dotenv(ROOT / ".env")

url = (os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL") or "").strip()
if not url:
    print("No hay DATABASE_URL en el .env. Ejecuta antes: neon env pull")
    raise SystemExit(1)

destino = normalize_database_url(url)
print(f"Servidor : {destino.split('@')[-1].split('/')[0]}")
print(f"Conexion : {'directa' if '-pooler' not in destino else 'pooler'}")

engine = create_engine(destino, pool_pre_ping=True, connect_args={"prepare_threshold": None})

tablas = [
    "users",
    "categories",
    "products",
    "orders",
    "order_items",
    "suppliers",
    "coupons",
    "reviews",
    "banners",
    "branches",
    "stock_movements",
]

with engine.connect() as conexion:
    version = conexion.execute(text("SELECT version()")).scalar()
    print(f"Postgres : {version.split(',')[0]}")
    print("\nContenido:")
    for tabla in tablas:
        total = conexion.execute(text(f'SELECT COUNT(*) FROM "{tabla}"')).scalar()
        print(f"  {tabla:<16} {total:>5}")

    revision = conexion.execute(text("SELECT version_num FROM alembic_version")).scalar()
    print(f"\nRevision de migraciones: {revision}")
    admin = conexion.execute(
        text("SELECT COUNT(*) FROM users WHERE role = 'admin'")
    ).scalar()
    print(f"Administradores: {admin}")

print("\nConexion OK.")
