.PHONY: help install dev-up dev-down test lint format clean docs

help:
	@echo "URL Shortener - Make Commands"
	@echo "=============================="
	@echo "make install       - Install dependencies"
	@echo "make dev-up        - Start development environment"
	@echo "make dev-down      - Stop development environment"
	@echo "make test          - Run tests"
	@echo "make test-verbose  - Run tests with verbose output"
	@echo "make coverage      - Run tests with coverage report"
	@echo "make lint          - Run code linting"
	@echo "make format        - Format code with black"
	@echo "make clean         - Clean up generated files"
	@echo "make docs          - Build documentation"

install:
	pip install -r requirements.txt

dev-up:
	docker-compose up -d
	@echo "Waiting for services..."
	sleep 10
	docker-compose exec -T api alembic upgrade head
	@echo "Development environment is ready!"
	@echo "API: http://localhost:8000/api/docs"

dev-down:
	docker-compose down

dev-logs:
	docker-compose logs -f api

test:
	pytest tests/

test-verbose:
	pytest tests/ -v -s

coverage:
	pytest tests/ --cov=src --cov-report=html

lint:
	ruff check .
	black --check .
	mypy src

format:
	black .
	isort .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .mypy_cache htmlcov .coverage

docs:
	mkdocs serve

migrations-create:
	docker-compose exec api alembic revision --autogenerate -m "$(message)"

migrations-up:
	docker-compose exec api alembic upgrade head

migrations-down:
	docker-compose exec api alembic downgrade -1

migrations-status:
	docker-compose exec api alembic current
