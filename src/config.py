"""Central configuration. All paths and connection strings live here so the
pipeline can be pointed at different environments without touching logic.

Warehouse target is DuckDB by default (zero-credential, reproducible). A
BigQuery target is documented in README under 'Swapping the warehouse'; the
loader is deliberately isolated in loaders.py so only one file changes.
"""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DUCKDB_PATH = PROJECT_ROOT / "data" / "warehouse.duckdb"

# Postgres OLTP source (docker-compose service name = 'postgres')
PG_DSN = os.environ.get(
    "PG_DSN",
    "host=localhost port=5432 dbname=shop user=etl password=etl",
)

# Public REST API that needs no key: Frankfurter FX rates (frankfurter.dev).
# Chosen because it's live, free, keyless, and returns clean JSON.
FX_API_BASE = os.environ.get("FX_API_BASE", "https://api.frankfurter.dev/v1")
FX_BASE_CURRENCY = "USD"
FX_SYMBOLS = ["EUR", "GBP", "EGP", "AED"]

# Incremental-load watermark file (records last successful high-water mark).
WATERMARK_PATH = PROJECT_ROOT / "data" / ".watermark.json"
