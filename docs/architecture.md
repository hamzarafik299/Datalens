# Architecture

## System overview

DataLens sits between ScrapBot and TrendForge.

```mermaid
flowchart LR
    A[ScrapBot\nproducts_raw] --> B[DataLens ETL]
    B --> C[Normalization + NLP]
    C --> D[Deduplication]
    D --> E[Winning Score Engine]
    E --> F[Analytics + Trend Snapshots]
    E --> G[products_scored]
    F --> H[Analytics APIs]
    G --> H
    H --> I[React Dashboard]
    H --> J[TrendForge]
```

## Backend layers

- `app/api`: route handlers and response models
- `app/services`: orchestration for auth, ETL, products, analytics
- `app/repositories`: database access and persistence boundaries
- `app/pipelines`: ingestion, normalization, NLP enrichment, deduplication
- `app/scoring`: explainable weighted scoring engine
- `app/analytics`: category growth, seasonality, price intelligence
- `app/auth`: JWT dependencies and role checks
- `app/scheduler`: APScheduler jobs for daily and weekly automation

## Data flow

1. `RawProductIngestion` pulls incremental records from `products_raw`.
2. `NormalizationPipeline` cleans names, categories, prices, and invalid records.
3. `NLPEnrichmentPipeline` extracts keywords, colors, materials, styles, and seasons.
4. `DeduplicationPipeline` groups near-identical products across platforms.
5. `WinningScoreEngine` computes popularity, social, trend, price, and unicity scores.
6. `ProductRepository` upserts `products_scored`, duplicate traces, and score history.
7. `AnalyticsService` writes dashboard snapshots and trend aggregates.

## Main tables

- `products_raw`: raw upstream input from ScrapBot
- `products_scored`: canonical analyzed products
- `product_duplicate_matches`: raw-to-cluster match log
- `product_score_history`: daily scoring history
- `trend_snapshots`: trend aggregates by dimension
- `analytics_snapshots`: API-ready dashboard payloads
- `etl_runs`: ETL execution audit
- `job_logs`: operational logs
- `users`: JWT-authenticated admin and analyst accounts

## Frontend architecture

- Router-based shell with authenticated SaaS dashboard layout
- React Query for API consumption and caching
- Recharts for score distribution, category momentum, and comparison radar
- Tailwind + CSS variables for light/dark themes and premium visual identity

