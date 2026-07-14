"""Generate seed data: messy flat files + a Postgres OLTP schema.
Run once before the first pipeline execution: `python -m src.seed_data`.
"""
from __future__ import annotations
import random
import datetime as dt

import pandas as pd
import psycopg2

from src import config

random.seed(42)
CATEGORIES = ["Electronics", "Home", "Toys", "Sports", "Books"]


def seed_files() -> None:
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)

    # products.xlsx — intentionally messy: whitespace, mixed case, thousands sep
    prods = []
    for i in range(1, 21):
        prods.append({
            "product_id": i,
            "product_name": f"Product {i}",
            "Category ": f"  {random.choice(CATEGORIES).lower()} ",
            "list_price": f"{random.randint(1,3)},{random.randint(100,999)}.00 ",
        })
    pd.DataFrame(prods).to_excel(config.DATA_RAW / "products.xlsx", index=False)

    # marketing_spend.csv — mixed date formats + currency formatting
    rows, base = [], dt.date(2024, 1, 1)
    fmts = ["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"]
    for i in range(60):
        d = base + dt.timedelta(days=i * 3)
        rows.append({
            "spend_date": d.strftime(random.choice(fmts)),
            "channel": random.choice(["search", "social", "email"]),
            "amount_usd": f"{random.randint(1,9)},{random.randint(100,999)}.00",
        })
    pd.DataFrame(rows).to_csv(config.DATA_RAW / "marketing_spend.csv", index=False)
    print("[seed] wrote products.xlsx and marketing_spend.csv")


def seed_postgres() -> None:
    conn = psycopg2.connect(config.PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("""
        DROP TABLE IF EXISTS orders;
        CREATE TABLE orders (
            order_id    SERIAL PRIMARY KEY,
            customer_id INT,
            product_id  INT,
            quantity    INT,
            unit_price  NUMERIC(10,2),
            order_ts    TIMESTAMP,
            updated_at  TIMESTAMP
        );
    """)
    base = dt.datetime(2024, 1, 1, 9, 0, 0)
    for i in range(200):
        ts = base + dt.timedelta(hours=i * 6)
        cur.execute(
            "INSERT INTO orders (customer_id, product_id, quantity, unit_price, order_ts, updated_at) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (random.randint(1, 50), random.randint(1, 20),
             random.randint(1, 5), round(random.uniform(10, 500), 2), ts, ts),
        )
    print("[seed] inserted 200 orders into Postgres")
    cur.close(); conn.close()


if __name__ == "__main__":
    seed_files()
    try:
        seed_postgres()
    except Exception as exc:  # Postgres may not be up in file-only demos
        print(f"[seed] skipped Postgres ({exc}). Start docker compose to enable it.")
