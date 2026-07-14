# Multi-Source ETL/ELT → Warehouse (Orchestrated)

An end-to-end data pipeline that ingests **three different source types** — a live
**REST API**, **messy CSV/Excel files**, and a **relational database (Postgres)** —
into a **DuckDB warehouse**, transforms them with SQL into a **star schema**, and
exposes **BI-ready analytics views**. Orchestrated on a schedule with **n8n**.

> Built to demonstrate the core data-integration loop: extract from heterogeneous
> sources, load to a warehouse, transform in-warehouse (ELT), model for analytics.

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the diagram and design notes.

```
REST API (FX)  ─┐
CSV / Excel    ─┼─► Python extractors ─► DuckDB staging ─► SQL transforms ─► star schema ─► BI views
Postgres OLTP  ─┘        (n8n schedules the run every 6h)
```

## What it demonstrates (mapped to real DE work)

| Capability | Where |
|---|---|
| REST API ingestion (params, error handling, fallback) | `src/extractors/api_extractor.py` |
| Messy flat-file cleaning (dates, currency, casing) | `src/extractors/file_extractor.py` |
| Relational **incremental** extraction (watermark) | `src/extractors/db_extractor.py` |
| ELT transforms → star schema | `sql/build_marts.sql` |
| Warehouse loading, engine-isolated | `src/transform/loaders.py` |
| Orchestration / scheduling | `n8n/workflow.json` |

## Quick start

### Option A — file + API sources only (no Docker)
```bash
pip install -r requirements.txt
python -m src.seed_data          # generates messy CSV/Excel (Postgres step auto-skips)
python -m src.pipeline           # runs API + file ingestion + transforms
```
`python -m src.pipeline` prints the top rows of `vw_sales_by_category`.

### Option B — full stack (Postgres + n8n) via Docker
```bash
docker compose up -d             # starts Postgres + n8n
pip install -r requirements.txt
python -m src.seed_data          # now also seeds 200 orders into Postgres
python -m src.pipeline           # full three-source run with incremental DB load
```
Then open n8n at http://localhost:5678, **import `n8n/workflow.json`**, and activate
it to run the pipeline every 6 hours.

## Sample output
```
category     year month order_lines units_sold revenue_usd
Books        2024   2         31       102.0     26098.02
Electronics  2024   1         33       102.0     25327.83
...
```

## Incremental loads
The Postgres extractor keeps a watermark (`data/.watermark.json`) of the max
`updated_at` seen. First run is a full load; later runs pull only changed rows.
Delete the watermark to force a full reload.

## Swapping the warehouse (DuckDB → BigQuery)
Only `src/transform/loaders.py` is warehouse-aware. To target BigQuery:
1. Replace `duckdb.connect(...)` with a BigQuery client (`google-cloud-bigquery`).
2. Change `load_staging` to `load_table_from_dataframe`.
3. `build_marts.sql` is standard SQL and ports with minor dialect edits.

DuckDB is the default because it needs **zero credentials** and makes the repo
clone-and-run. The README is explicit about what has actually been executed
(DuckDB) versus documented (BigQuery), by design.

## Project layout
```
src/extractors/   REST, file, and DB extractors
src/transform/    warehouse loaders (engine-isolated)
sql/              star-schema build (ELT)
n8n/              orchestration workflow
docs/             architecture diagram + decisions
```
