"""Extract FX rates from a live public REST API (Frankfurter).

Demonstrates real REST ingestion concerns an interviewer will ask about:
  - building request params, handling the HTTP response
  - pagination is not needed here (single doc) but date-ranged pulls are
  - graceful failure + a local fallback so the pipeline is runnable offline
"""
from __future__ import annotations
import json
import datetime as dt
from typing import Optional

import requests
import pandas as pd

from src import config


def fetch_fx_rates(on_date: Optional[str] = None) -> pd.DataFrame:
    """Return a tidy DataFrame: [rate_date, base_currency, quote_currency, rate].

    on_date: 'YYYY-MM-DD'. Defaults to latest.
    """
    endpoint = on_date if on_date else "latest"
    url = f"{config.FX_API_BASE}/{endpoint}"
    params = {"base": config.FX_BASE_CURRENCY, "symbols": ",".join(config.FX_SYMBOLS)}

    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        payload = resp.json()
    except (requests.RequestException, ValueError) as exc:
        # Offline / rate-limited fallback keeps the demo reproducible.
        print(f"[api_extractor] live fetch failed ({exc}); using fallback rates")
        payload = {
            "date": (on_date or dt.date.today().isoformat()),
            "base": config.FX_BASE_CURRENCY,
            "rates": {"EUR": 0.92, "GBP": 0.79, "EGP": 47.8, "AED": 3.67},
        }

    rows = [
        {
            "rate_date": payload["date"],
            "base_currency": payload["base"],
            "quote_currency": k,
            "rate": v,
        }
        for k, v in payload["rates"].items()
    ]
    df = pd.DataFrame(rows)
    print(f"[api_extractor] pulled {len(df)} FX rows for {payload['date']}")
    return df


if __name__ == "__main__":
    print(fetch_fx_rates().to_string(index=False))
