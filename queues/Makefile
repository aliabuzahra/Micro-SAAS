.PHONY: help install test test-cov run docker-up docker-down clean migrate migrate-check

help:
	@echo "Available commands:"
	@echo "  make install       - Install dependencies"
	@echo "  make test          - Run tests"
	@echo "  make test-cov      - Run tests with coverage"
	@echo "  make run           - Run the application"
	@echo "  make migrate       - Apply database migrations"
	@echo "  make migrate-check - Check migration status"
	@echo "  make docker-up     - Start PostgreSQL and Redis with Docker"
	@echo "  make docker-down   - Stop Docker services"
	@echo "  make clean         - Clean up generated files"

install:
	pip install -r requirements.txt

test:
	pytest

test-cov:
	pytest --cov=app --cov-report=html --cov-report=term-missing

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

migrate:
	python scripts/apply_migrations.py

migrate-check:
	python scripts/check_migrations.py

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.db" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage

