#!/bin/sh
set -e

echo "Running database migrations..."
flask --app "food_assistance:create_app('production')" db upgrade

echo "Starting Gunicorn..."
exec gunicorn --bind "0.0.0.0:${PORT:-5000}" "food_assistance:create_app('production')"
