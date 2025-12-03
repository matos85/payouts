#!/bin/bash
set -e

# Check if we need to run migrations (only for web container)
if [[ "$1" == "python" && "$2" == "manage.py" ]]; then
    echo "Waiting for database to be ready..."
    # Wait for PostgreSQL to be ready
    until python -c "import psycopg2; psycopg2.connect(dbname='$DB_NAME', user='$DB_USER', password='$DB_PASSWORD', host='$DB_HOST', port='$DB_PORT')" 2>/dev/null; do
      echo "Database is unavailable - sleeping"
      sleep 1
    done

    echo "Database is ready!"

    echo "Running migrations..."
    python manage.py migrate --noinput

    echo "Migrations completed!"
fi

# Execute the main command
exec "$@"

