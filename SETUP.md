# Команды для установки и запуска

## Установка зависимостей

### Windows (PowerShell)

```powershell
# Создать виртуальное окружение
python -m venv .venv

# Активировать виртуальное окружение
.venv\Scripts\Activate.ps1

# Установить зависимости
pip install -r requirements.txt
```

### Linux/Mac

```bash
# Создать виртуальное окружение
python3 -m venv .venv

# Активировать виртуальное окружение
source .venv/bin/activate

# Установить зависимости
pip install -r requirements.txt
```

## Настройка базы данных

### Создание базы данных PostgreSQL

```sql
CREATE DATABASE payout_db;
```

### Настройка переменных окружения

#### Windows (PowerShell)

```powershell
$env:DB_NAME="payout_db"
$env:DB_USER="postgres"
$env:DB_PASSWORD="postgres"
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
$env:CELERY_BROKER_URL="redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND="redis://localhost:6379/0"
```

#### Linux/Mac

```bash
export DB_NAME="payout_db"
export DB_USER="postgres"
export DB_PASSWORD="postgres"
export DB_HOST="localhost"
export DB_PORT="5432"
export CELERY_BROKER_URL="redis://localhost:6379/0"
export CELERY_RESULT_BACKEND="redis://localhost:6379/0"
```

## Запуск миграций

```bash
python manage.py makemigrations
python manage.py migrate
```

## Запуск приложения

### 1. Запуск Django сервера

```bash
python manage.py runserver
```

### 2. Запуск Celery worker (в отдельном терминале)

```bash
celery -A config worker --loglevel=info
```

## Использование Makefile

```bash
make install      # Установить зависимости
make migrate      # Выполнить миграции
make runserver    # Запустить сервер
make celery       # Запустить Celery worker
make test         # Запустить тесты
```

## Использование Docker

```bash
# Запустить все сервисы
docker-compose up --build

# Выполнить миграции
docker-compose exec web python manage.py migrate

# Остановить сервисы
docker-compose down
```

