.PHONY: help up down logs migrate seed test lint format

help:
	@echo "SupportIQ — available commands:"
	@echo "  make up         Start all services"
	@echo "  make down       Stop all services"
	@echo "  make logs       Tail logs"
	@echo "  make migrate    Run Alembic migrations"
	@echo "  make seed       Seed database with sample tickets"
	@echo "  make test       Run backend tests"
	@echo "  make lint       Run ruff + mypy"
	@echo "  make format     Run ruff format"

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f backend worker

migrate:
	docker compose exec backend alembic upgrade head

seed:
	docker compose exec backend python -m app.scripts.seed

test:
	cd backend && python -m pytest tests/ -v --tb=short

lint:
	cd backend && ruff check app/ && mypy app/

format:
	cd backend && ruff format app/
