"""Copia los datos de la base SQLite local a PostgreSQL (Neon / Render Postgres).

Uso:
    python scripts/importar_a_postgres.py --destino "postgresql://usuario:clave@host/db"

    # O leyendo DATABASE_URL del entorno / .env
    python scripts/importar_a_postgres.py

    # Borra el contenido del destino antes de copiar
    python scripts/importar_a_postgres.py --reemplazar

Antes de ejecutarlo, el destino debe tener el esquema creado:
    set DATABASE_URL=...  &&  flask --app run.py db upgrade
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402
from sqlalchemy import (  # noqa: E402
    Boolean,
    Date,
    DateTime,
    LargeBinary,
    MetaData,
    Numeric,
    create_engine,
    delete,
    func,
    insert,
    select,
    text,
)

from farmacia import normalize_database_url  # noqa: E402

load_dotenv(ROOT / ".env")


def convertir(valor, tipo):
    """Traduce valores crudos de SQLite al tipo que espera PostgreSQL."""
    if valor is None:
        return None
    if isinstance(tipo, Boolean):
        return bool(valor)
    if isinstance(tipo, Numeric):
        return Decimal(str(valor))
    if isinstance(tipo, LargeBinary):
        return bytes(valor)
    if isinstance(tipo, DateTime) and isinstance(valor, str):
        return datetime.fromisoformat(valor)
    if isinstance(tipo, Date) and isinstance(valor, str):
        return date.fromisoformat(valor[:10])
    return valor


def leer_origen(ruta: Path) -> sqlite3.Connection:
    if not ruta.exists():
        raise SystemExit(f"No existe la base de origen: {ruta}")
    # Sin PRAGMA de claves foraneas: solo leemos.
    return sqlite3.connect(f"file:{ruta}?mode=ro", uri=True)


def copiar(origen: sqlite3.Connection, destino, reemplazar: bool) -> None:
    meta = MetaData()
    meta.reflect(bind=destino)

    origen.row_factory = sqlite3.Row
    tablas_origen = {
        fila[0]
        for fila in origen.execute("SELECT name FROM sqlite_master WHERE type='table'")
    }
    # alembic_version es estado de las migraciones, no datos de la aplicación.
    tablas_origen.discard("alembic_version")

    with destino.begin() as conexion:
        if reemplazar:
            # Orden inverso a las dependencias para respetar las claves foraneas.
            for tabla in reversed(meta.sorted_tables):
                conexion.execute(delete(tabla))

        for tabla in meta.sorted_tables:
            if tabla.name not in tablas_origen:
                print(f"  - {tabla.name}: no existe en el origen, se omite")
                continue

            columnas = [c.name for c in tabla.columns]
            filas = origen.execute(f'SELECT * FROM "{tabla.name}"').fetchall()
            if not filas:
                print(f"  - {tabla.name}: 0 filas")
                continue

            disponibles = set(filas[0].keys())
            registros = []
            for fila in filas:
                registros.append(
                    {
                        columna.name: convertir(fila[columna.name], columna.type)
                        for columna in tabla.columns
                        if columna.name in disponibles
                    }
                )

            conexion.execute(insert(tabla), registros)
            print(f"  - {tabla.name}: {len(registros)} filas")

        reiniciar_secuencias(conexion, meta)


def reiniciar_secuencias(conexion, meta: MetaData) -> None:
    """Ajusta los contadores SERIAL para que los nuevos INSERT no choquen."""
    if conexion.dialect.name != "postgresql":
        return

    for tabla in meta.sorted_tables:
        if "id" not in tabla.columns:
            continue
        secuencia = conexion.execute(
            text("SELECT pg_get_serial_sequence(:tabla, 'id')"),
            {"tabla": tabla.name},
        ).scalar()
        if not secuencia:
            continue
        maximo = conexion.execute(select(func.max(tabla.c.id))).scalar() or 1
        conexion.execute(
            text("SELECT setval(:secuencia, :valor, true)"),
            {"secuencia": secuencia, "valor": maximo},
        )


def contar(engine) -> None:
    meta = MetaData()
    meta.reflect(bind=engine)
    print("\nResumen del destino:")
    with engine.connect() as conexion:
        for tabla in meta.sorted_tables:
            total = conexion.execute(select(func.count()).select_from(tabla)).scalar()
            if total:
                print(f"  {tabla.name:<16} {total:>5}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Copia SQLite -> PostgreSQL")
    parser.add_argument(
        "--origen",
        default=str(ROOT / "instance" / "farmacia.db"),
        help="Ruta de la base SQLite de origen",
    )
    parser.add_argument(
        "--destino",
        default=os.getenv("DATABASE_URL", ""),
        help="Cadena de conexion PostgreSQL de destino",
    )
    parser.add_argument(
        "--reemplazar",
        action="store_true",
        help="Borra las tablas del destino antes de copiar",
    )
    args = parser.parse_args()

    if not args.destino:
        print("Falta --destino o la variable DATABASE_URL.")
        return 1
    if args.destino.startswith("sqlite"):
        print("El destino debe ser PostgreSQL, no SQLite.")
        return 1

    origen = leer_origen(Path(args.origen))
    destino = create_engine(normalize_database_url(args.destino), pool_pre_ping=True)

    print(f"Origen : {args.origen}")
    print(f"Destino: {destino.url.render_as_string(hide_password=True)}")
    print("\nCopiando tablas...")
    copiar(origen, destino, args.reemplazar)
    origen.close()

    contar(destino)
    print("\nListo. Los datos ya estan en PostgreSQL.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
