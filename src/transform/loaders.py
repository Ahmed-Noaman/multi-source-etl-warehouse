"""Warehouse loaders. This is the ONLY file that knows about the warehouse
engine, so swapping DuckDB -> BigQuery touches one place (see README).
"""
from __future__ import annotations
import duckdb
import pandas as pd

from src import config


def get_connection() -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(config.DUCKDB_PATH))


def load_staging(con: duckdb.DuckDBPyConnection, name: str, df: pd.DataFrame) -> None:
    """Replace-load a staging table from a DataFrame."""
    con.register("df_tmp", df)
    con.execute(f"CREATE OR REPLACE TABLE staging_{name} AS SELECT * FROM df_tmp")
    con.unregister("df_tmp")
    print(f"[loaders] staged staging_{name}: {len(df)} rows")


def run_sql_file(con: duckdb.DuckDBPyConnection, path) -> None:
    con.execute(path.read_text())
    print(f"[loaders] executed {path.name}")
