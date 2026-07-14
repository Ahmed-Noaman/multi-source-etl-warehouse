"""Extract from the Postgres OLTP source with INCREMENTAL loading.

Incremental load is a core DE competency an interviewer will ask about. We keep
a watermark (max updated_at seen) and only pull rows newer than it. First run
pulls everything; subsequent runs pull only deltas.
"""
from __future__ import annotations
import json
import datetime as dt

import pandas as pd
import psycopg2

from src import config


def _read_watermark() -> str:
    if config.WATERMARK_PATH.exists():
        return json.loads(config.WATERMARK_PATH.read_text())["orders_updated_at"]
    return "1970-01-01T00:00:00"


def _write_watermark(value: str) -> None:
    config.WATERMARK_PATH.write_text(json.dumps({"orders_updated_at": value}))


def extract_orders_incremental() -> pd.DataFrame:
    """Pull orders updated since the last watermark; advance the watermark."""
    since = _read_watermark()
    conn = psycopg2.connect(config.PG_DSN)
    try:
        query = """
            SELECT order_id, customer_id, product_id, quantity,
                   unit_price, order_ts, updated_at
            FROM orders
            WHERE updated_at > %s
            ORDER BY updated_at
        """
        df = pd.read_sql(query, conn, params=[since])
    finally:
        conn.close()

    if not df.empty:
        new_wm = pd.to_datetime(df["updated_at"]).max().isoformat()
        _write_watermark(new_wm)
        print(f"[db_extractor] orders: {len(df)} new/changed rows (watermark -> {new_wm})")
    else:
        print(f"[db_extractor] orders: 0 new rows since {since}")
    return df


if __name__ == "__main__":
    print(extract_orders_incremental().head().to_string(index=False))
