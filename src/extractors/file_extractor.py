"""Extract + clean messy flat files (CSV/Excel).

The seed files are intentionally messy (mixed date formats, stray whitespace,
inconsistent casing, thousands separators) so the cleaning code is real, not
decorative. This is the 'messy CSV/Excel/JSON' JD line, demonstrated.
"""
from __future__ import annotations
import pandas as pd

from src import config


def _clean_money(series: pd.Series) -> pd.Series:
    """'1,299.00 ' -> 1299.00 ; '' -> NaN."""
    return (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.strip()
        .replace({"": None, "nan": None})
        .astype(float)
    )


def extract_products() -> pd.DataFrame:
    """Product catalogue from Excel (messy)."""
    path = config.DATA_RAW / "products.xlsx"
    df = pd.read_excel(path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df["category"] = df["category"].str.strip().str.title()
    df["list_price"] = _clean_money(df["list_price"])
    df = df.dropna(subset=["product_id"]).drop_duplicates("product_id")
    print(f"[file_extractor] products: {len(df)} clean rows")
    return df


def extract_marketing_spend() -> pd.DataFrame:
    """Marketing spend from CSV (messy dates + currency)."""
    path = config.DATA_RAW / "marketing_spend.csv"
    df = pd.read_csv(path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    # Dates arrive in mixed formats; coerce robustly.
    df["spend_date"] = pd.to_datetime(df["spend_date"], errors="coerce", format="mixed")
    df["amount_usd"] = _clean_money(df["amount_usd"])
    df = df.dropna(subset=["spend_date", "amount_usd"])
    print(f"[file_extractor] marketing_spend: {len(df)} clean rows")
    return df


if __name__ == "__main__":
    print(extract_products().head().to_string(index=False))
    print(extract_marketing_spend().head().to_string(index=False))
