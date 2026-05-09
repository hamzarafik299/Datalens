CREATE MATERIALIZED VIEW IF NOT EXISTS mv_top_products AS
SELECT
    id,
    product_name_clean,
    category_normalized,
    source_primary,
    price_mad,
    winning_score,
    trend_30d,
    computed_at
FROM products_scored
WHERE is_active = TRUE
ORDER BY winning_score DESC;

CREATE UNIQUE INDEX IF NOT EXISTS ix_mv_top_products_id
ON mv_top_products (id);

CREATE MATERIALIZED VIEW IF NOT EXISTS mv_category_price_heatmap AS
SELECT
    category_normalized,
    CASE
        WHEN price_mad < 150 THEN '0-149'
        WHEN price_mad < 300 THEN '150-299'
        WHEN price_mad < 500 THEN '300-499'
        ELSE '500+'
    END AS price_band,
    COUNT(*) AS product_count,
    ROUND(AVG(winning_score)::numeric, 2) AS avg_score
FROM products_scored
GROUP BY 1, 2;

CREATE UNIQUE INDEX IF NOT EXISTS ix_mv_category_price_heatmap_category_band
ON mv_category_price_heatmap (category_normalized, price_band);

REFRESH MATERIALIZED VIEW mv_top_products;
REFRESH MATERIALIZED VIEW mv_category_price_heatmap;

