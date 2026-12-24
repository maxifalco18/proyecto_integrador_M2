"""Load the source CSV files into the raw tables of PostgreSQL.

Every run replaces the raw data in one transaction: if a file is missing or a row
breaks a constraint, nothing changes and the script ends with an error.
"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, Connection, create_engine, text

ROOT = Path(__file__).resolve().parents[1]

# File -> table, in foreign key order
FILES = {
    "1.Usuarios.csv": "usuarios",
    "2.Categorias.csv": "categorias",
    "3.Productos.csv": "productos",
    "4.ordenes.csv": "ordenes",
    "5.detalle_ordenes.csv": "detalleordenes",
    "8.metodos_pago.csv": "metodospago",
    "7.carrito.csv": "carrito",
    "10.resenas_productos.csv": "resenasproductos",
    "11.historial_pagos.csv": "historialpagos",
    "9.ordenes_metodospago.csv": "ordenesmetodospago",
}

# Not needed for analysis, so they never reach the warehouse
EXCLUDED_COLUMNS = ["contraseña"]


def read_csv(path: Path) -> pd.DataFrame:
    try:
        df = pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="latin-1")
    df.columns = [column.strip().lower() for column in df.columns]
    return df.drop(columns=EXCLUDED_COLUMNS, errors="ignore")


def load(connection: Connection, data_dir: Path) -> dict[str, int]:
    """Replace the content of every raw table. Returns the rows loaded per table."""
    missing = [name for name in FILES if not (data_dir / name).exists()]
    if missing:
        raise FileNotFoundError(f"missing files in {data_dir}: {', '.join(missing)}")

    connection.execute(text((ROOT / "sql" / "raw_tables.sql").read_text(encoding="utf-8")))
    connection.execute(text(f"TRUNCATE {', '.join(FILES.values())}"))
    loaded = {}
    for name, table in FILES.items():
        df = read_csv(data_dir / name)
        df.to_sql(table, connection, if_exists="append", index=False, method="multi", chunksize=1000)
        loaded[table] = len(df)
    return loaded


def main() -> None:
    load_dotenv(ROOT / ".env")
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "pi_m2_user"),
        password=os.getenv("DB_PASSWORD", "pi_m2_pass"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "pi_m2_db"),
    )
    with create_engine(url).begin() as connection:
        loaded = load(connection, ROOT / os.getenv("DATA_DIR", "sample_data"))
    for table, rows in loaded.items():
        print(f"{table}: {rows} rows")


if __name__ == "__main__":
    main()
