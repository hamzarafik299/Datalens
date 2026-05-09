SELECT
    category_normalized,
    COUNT(*) AS total_products,
    ROUND(AVG(winning_score)::numeric, 2) AS avg_score,
    ROUND(AVG(trend_30d)::numeric, 4) AS avg_trend_30d
FROM products_scored
WHERE computed_at >= NOW() - INTERVAL '30 days'
GROUP BY category_normalized
ORDER BY avg_score DESC;

SELECT
    source_primary,
    COUNT(*) AS product_count,
    ROUND(AVG(winning_score)::numeric, 2) AS avg_score
FROM products_scored
GROUP BY source_primary
ORDER BY avg_score DESC;

