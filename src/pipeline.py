"""End-to-end pipeline entrypoint.

Flow: extract (API + files + DB) -> stage in warehouse -> SQL transforms ->
star schema + analytics views. n8n calls this on a schedule (see n8n/), but it
also runs standalone: `python -m src.pipeline`.
"""
from __future__ import annotations
import sys

from src import config
from src.extractors.api_extractor import fetch_fx_rates
from src.extractors.file_extractor import extract_products, extract_marketing_spend
from src.extractors.db_extractor import extract_orders_incremental
from src.transform import loaders


def run() -> int:
    print("=== multi-source ETL/ELT pipeline start ===")

    # 1. EXTRACT
    fx = fetch_fx_rates()
    products = extract_products()
    spend = extract_marketing_spend()
    orders = extract_orders_incremental()

    # 2. LOAD to staging
    con = loaders.get_connection()
    loaders.load_staging(con, "fx_rates", fx)
    loaders.load_staging(con, "products", products)
    loaders.load_staging(con, "marketing_spend", spend)
    if not orders.empty:
        loaders.load_staging(con, "orders", orders)
    else:
        # keep prior staging_orders if this run had no deltas
        exists = con.execute(
            "SELECT count(*) FROM information_schema.tables "
            "WHERE table_name = 'staging_orders'"
        ).fetchone()[0]
        if not exists:
            print("[pipeline] no orders and no prior staging_orders; aborting transforms")
            return 1

    # 3. TRANSFORM (ELT: SQL runs inside the warehouse)
    loaders.run_sql_file(con, config.PROJECT_ROOT / "sql" / "build_marts.sql")

    # 4. quick proof-of-life
    preview = con.execute("SELECT * FROM vw_sales_by_category LIMIT 5").fetchdf()
    print("\n[pipeline] vw_sales_by_category (top rows):")
    print(preview.to_string(index=False))
    con.close()
    print("=== pipeline complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(run())
