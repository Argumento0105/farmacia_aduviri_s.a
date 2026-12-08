"""Exporta el esquema y una copia de la base SQLite para diagramas.

Uso:
    .venv\\Scripts\\python.exe scripts\\exportar_bd.py

Genera en docs/bd/:
  - esquema.sql             -> solo CREATE TABLE / CREATE INDEX
  - farmacia-demo-datos.sql -> esquema + datos de demostración
  - farmacia-demo.sqlite    -> copia limpia de la base con datos
  - farmacia-esquema.sqlite -> base vacía solo con la estructura
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "instance" / "farmacia.db"
OUT = ROOT / "docs" / "bd"

SKIP_TABLES = {"sqlite_sequence", "alembic_version"}


def quote(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, bytes):
        return "X'" + value.hex() + "'"
    text = str(value).replace("'", "''")
    return f"'{text}'"


def main() -> None:
    if not SRC.exists():
        raise SystemExit(f"No existe la base: {SRC}")

    OUT.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(SRC)
    conn.row_factory = sqlite3.Row

    tables = [
        row["name"]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        if row["name"] not in SKIP_TABLES and not row["name"].startswith("sqlite_")
    ]
    indexes = [
        row["sql"]
        for row in conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
        )
    ]

    ddl: list[str] = []
    for table in tables:
        row = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        if row and row["sql"]:
            ddl.append(row["sql"].strip().rstrip(";") + ";")
    ddl.extend(index.strip().rstrip(";") + ";" for index in indexes)

    header = [
        "-- Esquema de la base de datos · Farmacias Aduviri S.A.",
        "-- Generado desde instance/farmacia.db (SQLite).",
        "-- Sirve para dbdiagram.io, drawSQL, MySQL Workbench, DBeaver, etc.",
        "",
        "PRAGMA foreign_keys = ON;",
        "",
    ]
    (OUT / "esquema.sql").write_text("\n".join(header + ddl) + "\n", encoding="utf-8")

    # Volcado completo: esquema + datos. Se desactivan las FK durante la
    # importación porque las tablas se insertan en orden alfabético.
    dump = [
        "-- Volcado completo de la base · Farmacias Aduviri S.A.",
        "-- Esquema + datos de demostración (SQLite).",
        "",
        "PRAGMA foreign_keys = OFF;",
        "",
        "BEGIN TRANSACTION;",
    ]
    dump.append("")
    dump.extend(ddl)
    dump.append("")
    for table in tables:
        rows = conn.execute(f'SELECT * FROM "{table}"').fetchall()
        if not rows:
            continue
        columns = rows[0].keys()
        column_list = ", ".join(f'"{column}"' for column in columns)
        dump.append(f"-- Datos de {table} ({len(rows)} filas)")
        for row in rows:
            values = ", ".join(quote(row[column]) for column in columns)
            dump.append(f'INSERT INTO "{table}" ({column_list}) VALUES ({values});')
        dump.append("")
    dump.append("COMMIT;")
    dump.append("PRAGMA foreign_keys = ON;")
    (OUT / "farmacia-demo-datos.sql").write_text(
        "\n".join(dump) + "\n", encoding="utf-8"
    )

    # Copia consistente de la base con datos.
    target = OUT / "farmacia-demo.sqlite"
    if target.exists():
        target.unlink()
    conn.execute("VACUUM INTO ?", (str(target),))

    # Base vacía solo con la estructura.
    empty = OUT / "farmacia-esquema.sqlite"
    if empty.exists():
        empty.unlink()
    empty_conn = sqlite3.connect(empty)
    empty_conn.executescript("\n".join(ddl))
    empty_conn.commit()
    empty_conn.close()

    print(f"Tablas: {len(tables)} -> {', '.join(tables)}")
    print(f"Índices: {len(indexes)}")
    for name in (
        "esquema.sql",
        "farmacia-demo-datos.sql",
        "farmacia-demo.sqlite",
        "farmacia-esquema.sqlite",
    ):
        path = OUT / name
        print(f"  {path.relative_to(ROOT)}  ({path.stat().st_size:,} bytes)")

    conn.close()


if __name__ == "__main__":
    main()
