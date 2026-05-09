# Developer Guide

## Backend workflow

- FastAPI entrypoint: `backend/app/main.py`
- Migration commands:

```bash
cd backend
alembic upgrade head
alembic downgrade -1
```

- Run backend locally:

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

## Frontend workflow

```bash
cd frontend
npm install
npm run dev
```

## ETL extension points

- Add category aliases in `app/pipelines/normalization.py`
- Extend vocabularies in `app/pipelines/enrichment.py`
- Tune fuzzy match thresholds in `app/pipelines/deduplication.py`
- Adjust score weights in `app/scoring/engine.py`

## Scheduler operations

- Daily ETL job: `run_daily_etl`
- Weekly analytics refresh: `run_weekly_deep_analysis`
- Manual API triggers are available for admins under `/api/v1/jobs/*`

