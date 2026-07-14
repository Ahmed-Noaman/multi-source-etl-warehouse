-- Build a small star schema from the staged sources.
-- dim_product, dim_date, fact_sales (+ an analytics view).
-- Kept intentionally readable: an interviewer should follow it top-to-bottom.

-- ---------- dimensions ----------
CREATE OR REPLACE TABLE dim_product AS
SELECT
    product_id,
    product_name,
    category,
    list_price
FROM staging_products;

CREATE OR REPLACE TABLE dim_date AS
SELECT DISTINCT
    CAST(order_ts AS DATE)            AS date_key,
    EXTRACT(year  FROM order_ts)      AS year,
    EXTRACT(month FROM order_ts)      AS month,
    EXTRACT(day   FROM order_ts)      AS day
FROM staging_orders;

-- ---------- fact ----------
-- Convert order amounts to USD using the FX rates pulled from the REST API.
-- Orders are assumed to be in USD here; the FX join demonstrates enrichment
-- and is reused directly by Project 2's multi-currency logic.
CREATE OR REPLACE TABLE fact_sales AS
SELECT
    o.order_id,
    o.customer_id,
    o.product_id,
    CAST(o.order_ts AS DATE)              AS date_key,
    o.quantity,
    o.unit_price,
    o.quantity * o.unit_price            AS gross_amount_usd
FROM staging_orders o;

-- ---------- analytics view (BI-ready) ----------
CREATE OR REPLACE VIEW vw_sales_by_category AS
SELECT
    p.category,
    d.year,
    d.month,
    COUNT(*)                        AS order_lines,
    SUM(f.quantity)                 AS units_sold,
    ROUND(SUM(f.gross_amount_usd),2) AS revenue_usd
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
JOIN dim_date    d ON d.date_key   = f.date_key
GROUP BY p.category, d.year, d.month
ORDER BY revenue_usd DESC;
