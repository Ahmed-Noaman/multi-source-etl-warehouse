# Architecture

```mermaid
flowchart LR
    A[REST API\nFX rates] -->|requests| E[Python extractors]
    B[CSV / Excel\nmarketing + products] -->|pandas clean| E
    C[(Postgres OLTP\norders)] -->|incremental\nwatermark| E
    E --> S[Staging tables\nDuckDB]
    S --> T[SQL transforms\nbuild_marts.sql]
    T --> D1[dim_product]
    T --> D2[dim_date]
    T --> F[fact_sales]
    F --> V[vw_sales_by_category\nBI-ready view]
    N[n8n scheduler\nevery 6h] -.triggers.-> E
```

## Design decisions

- **Three source *types*, not three sources.** Proving REST + flat-file + relational
  ingestion is the point; each has different failure modes (HTTP errors, dirty
  strings, deltas) handled explicitly.
- **Incremental load** on the DB source via a watermark file — only changed rows move.
- **ELT, not just ETL:** heavy shaping happens in SQL inside the warehouse
  (`build_marts.sql`), which is how modern warehouse pipelines are built.
- **Loader isolation:** `loaders.py` is the only warehouse-aware module, so the
  DuckDB → BigQuery swap is one file.
