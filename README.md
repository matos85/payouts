# Payout Service

REST-сервис для управления заявками на выплату средств с асинхронной обработкой через Celery.

## Технологический стек

- Python 3.10+
- Django 4.2+
- Django REST Framework
- Celery + Redis
- PostgreSQL
- pytest (для тестирования)

## Установка и запуск

### Предварительные требования

- Python 3.10 или выше
- PostgreSQL
- Redis

### Быстрый запуск с Docker (рекомендуется)

Если у вас установлен Docker и Docker Compose, можно быстро запустить весь проект:

```bash
# Собрать и запустить все сервисы
# Миграции выполняются автоматически при старте контейнера
docker-compose up --build
```

Сервисы будут доступны:
- Django API: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

**Примечание:** Миграции базы данных выполняются автоматически при запуске контейнера `web`, поэтому после `docker-compose up --build` сервис сразу готов к использованию.

Создать суперпользователя (опционально):
```bash
docker-compose exec web python manage.py createsuperuser
```

Остановка:
```bash
docker-compose down
```

Остановка с удалением данных:
```bash
docker-compose down -v
```

### Установка зависимостей

```bash
# Активируйте виртуальное окружение (если используете)
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Установите зависимости
pip install -r requirements.txt
```

### Настройка базы данных

1. Создайте базу данных PostgreSQL:
```sql
CREATE DATABASE payout_db;
```

2. Настройте переменные окружения (опционально, можно использовать значения по умолчанию):
```bash
# Windows PowerShell
$env:DB_NAME="payout_db"
$env:DB_USER="postgres"
$env:DB_PASSWORD="postgres"
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
$env:CELERY_BROKER_URL="redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND="redis://localhost:6379/0"

# Linux/Mac
export DB_NAME="payout_db"
export DB_USER="postgres"
export DB_PASSWORD="postgres"
export DB_HOST="localhost"
export DB_PORT="5432"
export CELERY_BROKER_URL="redis://localhost:6379/0"
export CELERY_RESULT_BACKEND="redis://localhost:6379/0"
```

### Запуск миграций

```bash
python manage.py makemigrations
python manage.py migrate
```

### Запуск приложения

#### 1. Запуск Django сервера

```bash
python manage.py runserver
```

Сервер будет доступен по адресу: http://127.0.0.1:8000/

#### 2. Запуск Celery worker

В отдельном терминале:

```bash
celery -A config worker --loglevel=info
```

### Использование Makefile

Для удобства можно использовать команды из Makefile:

```bash
make install          # Установить зависимости
make migrate          # Выполнить миграции
make runserver        # Запустить сервер
make celery           # Запустить Celery worker
make test             # Запустить тесты
make shell            # Открыть Django shell
```

## API Endpoints

### Список заявок
```
GET /api/payouts/
```

### Получение заявки по ID
```
GET /api/payouts/{id}/
```

### Создание новой заявки
```
POST /api/payouts/
Content-Type: application/json

{
    "amount": "100.00",
    "currency": "USD",
    "recipient_details": "Account: 1234567890, Bank: Test Bank",
    "description": "Payment for services"
}
```

При создании заявки автоматически запускается Celery-задача для асинхронной обработки.

### Частичное обновление заявки
```
PATCH /api/payouts/{id}/
Content-Type: application/json

{
    "status": "completed"
}
```

### Удаление заявки
```
DELETE /api/payouts/{id}/
```

## Примеры использования

### Создание заявки через curl

```bash
curl -X POST http://127.0.0.1:8000/api/payouts/ \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "500.00",
    "currency": "USD",
    "recipient_details": "Card: 4111111111111111",
    "description": "Monthly payment"
  }'
```

### Получение списка заявок

```bash
curl http://127.0.0.1:8000/api/payouts/
```

### Обновление статуса заявки

```bash
curl -X PATCH http://127.0.0.1:8000/api/payouts/1/ \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

## Тестирование

Запуск тестов:

```bash
pytest
```

Или через Makefile:

```bash
make test
```

Тесты включают:
- Тест успешного создания заявки
- Тест проверки вызова Celery-задачи при создании
- Тесты валидации полей
- Тесты CRUD операций

## Модель данных

### Payout (Заявка на выплату)

- `id` - Уникальный идентификатор
- `amount` - Сумма выплаты (Decimal, положительное число)
- `currency` - Валюта (3-буквенный ISO код: USD, EUR, RUB и т.д.)
- `recipient_details` - Реквизиты получателя (текст, до 1000 символов)
- `status` - Статус заявки (pending, processing, completed, failed, cancelled)
- `description` - Опциональное описание (до 500 символов)
- `created_at` - Дата создания
- `updated_at` - Дата последнего обновления

## Валидация

При создании заявки проверяется:
- Обязательность полей (amount, currency, recipient_details)
- Положительность суммы
- Формат валюты (3 буквы)
- Длина строковых полей (recipient_details до 1000 символов, description до 500)

## Асинхронная обработка

При создании заявки автоматически запускается Celery-задача `process_payout`, которая:
1. Изменяет статус заявки на `processing`
2. Имитирует обработку (валидация, проверки)
3. Обновляет статус на `completed` или `failed` в зависимости от результата

## Деплой в продакшн

### Необходимые сервисы

1. **PostgreSQL** - база данных
2. **Redis** - брокер сообщений для Celery
3. **Django приложение** - основной веб-сервер
4. **Celery worker** - обработчик фоновых задач
5. **Celery beat** (опционально) - для периодических задач

### Варианты деплоя

#### Вариант 1: Docker Compose

Использовать предоставленные `Dockerfile` и `docker-compose.yml` для развертывания всех сервисов в контейнерах.

#### Вариант 2: Systemd (Linux)

1. **Django приложение** (Gunicorn + Nginx):
   - Запуск через Gunicorn: `gunicorn config.wsgi:application --bind 0.0.0.0:8000`
   - Nginx как reverse proxy
   - Systemd unit для автоматического запуска

2. **Celery worker**:
   - Systemd unit для запуска: `celery -A config worker --loglevel=info`
   - Можно запустить несколько воркеров для масштабирования

3. **Redis и PostgreSQL**:
   - Установка через пакетный менеджер или Docker
   - Настройка персистентности и бэкапов

### Минимальные шаги подготовки окружения

1. **Установка зависимостей**:
   ```bash
   pip install -r requirements.txt gunicorn
   ```

2. **Настройка переменных окружения**:
   - `SECRET_KEY` - секретный ключ Django
   - `DEBUG=False` - отключить режим отладки
   - `ALLOWED_HOSTS` - список разрешенных хостов
   - Настройки базы данных
   - Настройки Redis для Celery

3. **Миграции базы данных**:
   ```bash
   python manage.py migrate
   ```

4. **Сбор статических файлов** (если используется):
   ```bash
   python manage.py collectstatic
   ```

5. **Запуск сервисов**:
   - Django через Gunicorn
   - Celery worker(ы)
   - Redis и PostgreSQL

### Рекомендации для продакшна

- Использовать переменные окружения для всех секретов
- Настроить логирование
- Использовать мониторинг (Sentry, Prometheus)
- Настроить бэкапы базы данных
- Использовать SSL/TLS
- Настроить rate limiting
- Использовать несколько Celery workers для масштабирования
- Настроить retry механизм для задач Celery

## Структура проекта

```
.
├── config/              # Основные настройки проекта
│   ├── __init__.py
│   ├── settings.py      # Настройки Django
│   ├── urls.py          # Главный URL конфиг
│   ├── wsgi.py
│   ├── asgi.py
│   └── celery.py        # Конфигурация Celery
├── payouts/             # Приложение для работы с выплатами
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py        # Модель Payout
│   ├── serializers.py   # Сериализаторы DRF
│   ├── views.py         # ViewSet для API
│   ├── urls.py          # URL маршруты
│   ├── tasks.py         # Celery задачи
│   ├── admin.py         # Админка Django
│   └── tests.py         # Тесты
├── manage.py
├── requirements.txt     # Зависимости проекта
├── Makefile            # Команды для удобства
└── README.md           # Документация

```

## Лицензия

Проект создан в рамках тестового задания.

