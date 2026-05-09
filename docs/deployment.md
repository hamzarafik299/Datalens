# Deployment Guide

## Local Docker deployment

```bash
cp .env.example .env
docker compose up --build
```

Services:

- Frontend: `http://localhost:4173`
- Backend API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## Production topology

- Run PostgreSQL as a managed service with automated backups
- Run Redis as a managed cache for API caching and future queueing
- Deploy backend and frontend as separate containers
- Terminate TLS at an ingress or reverse proxy
- Store secrets in a vault or deployment platform secret store

## Recommended production settings

- Rotate `SECRET_KEY`
- Replace bootstrap admin credentials
- Restrict `CORS_ORIGINS`
- Enable observability and log shipping
- Add PgBouncer if concurrent traffic grows
- Refresh materialized views on a schedule

## CI/CD shape

Suggested pipeline:

1. Install backend and frontend dependencies
2. Run backend tests
3. Run frontend typecheck/build
4. Build Docker images
5. Apply migrations in target environment
6. Deploy backend, then frontend

