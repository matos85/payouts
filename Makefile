.PHONY: help install migrate runserver test celery worker shell clean docker-up docker-down docker-migrate

help:
	@echo "Available commands:"
	@echo "  make install        - Install dependencies"
	@echo "  make migrate        - Run database migrations"
	@echo "  make runserver      - Start Django development server"
	@echo "  make test           - Run tests"
	@echo "  make celery         - Start Celery worker"
	@echo "  make shell          - Open Django shell"
	@echo "  make clean          - Remove Python cache files"
	@echo "  make docker-up      - Start all services with Docker Compose"
	@echo "  make docker-down    - Stop all services"
	@echo "  make docker-migrate - Run migrations in Docker container"

install:
	pip install -r requirements.txt

migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

runserver:
	python manage.py runserver

test:
	pytest

celery:
	celery -A config worker --loglevel=info

shell:
	python manage.py shell

clean:
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down

docker-migrate:
	docker-compose exec web python manage.py migrate

