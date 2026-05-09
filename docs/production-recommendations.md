# Production Recommendations

- Replace heuristic FX conversion with a managed exchange-rate feed.
- Add image hashing or multimodal embeddings for stronger cross-platform deduplication.
- Move scheduled jobs to Celery workers if ETL volume grows beyond in-process scheduling comfort.
- Add row-level lineage fields to track how each `products_scored` record was formed.
- Introduce warehouse-friendly snapshot tables if TrendForge needs long-term analytics joins.
- Add Sentry, Prometheus metrics, and structured log aggregation.
- Add real authentication flows on the frontend if non-admin users will access the dashboard.
