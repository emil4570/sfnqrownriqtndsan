#!/bin/sh

set -e

echo "Применение алембика"
#alembic -x db_url=postgresql+psycopg2://postgres:@postgres:5432/postgres upgrade head
alembic -x db_url=postgresql+psycopg2://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB} upgrade head

echo "Запуск FastAPI"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
