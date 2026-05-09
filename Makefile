PYTHON ?= python

.PHONY: backend-install frontend-install test lint format dev-backend dev-frontend up down

backend-install:
	cd backend && $(PYTHON) -m pip install -r requirements.txt

frontend-install:
	cd frontend && npm install

test:
	cd backend && pytest

lint:
	cd backend && ruff check app tests
	cd frontend && npm run lint

format:
	cd backend && ruff format app tests
	cd frontend && npm run format

dev-backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev -- --host 0.0.0.0 --port 5173

up:
	docker compose up --build

down:
	docker compose down -v

