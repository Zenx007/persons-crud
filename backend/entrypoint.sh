#!/bin/sh
set -e

echo "Aplicando migrations (Alembic)..."
alembic upgrade head

exec "$@"
