# Test Strategy

This repository ships executable backend unit/API tests under [`backend/tests`](../backend/tests).

Recommended additions for a live production rollout:

- contract tests against the ScrapBot `products_raw` table
- end-to-end browser tests for the dashboard
- load tests for `/top-products`, `/dashboard/stats`, and ETL throughput
- scheduler smoke tests in CI with ephemeral PostgreSQL and Redis
