#!/usr/bin/env bash
set -euo pipefail

DATA_DIR="${RAILWAY_VOLUME_MOUNT_PATH:-/data}"
if [ -d "$DATA_DIR" ] || mkdir -p "$DATA_DIR" 2>/dev/null; then
  export EXPORT_DIR="${EXPORT_DIR:-$DATA_DIR/exports}"
  export CELERY_BEAT_SCHEDULE_FILE="${CELERY_BEAT_SCHEDULE_FILE:-$DATA_DIR/celerybeat-schedule}"
else
  export EXPORT_DIR="${EXPORT_DIR:-$(pwd)/instance/exports}"
  export CELERY_BEAT_SCHEDULE_FILE="${CELERY_BEAT_SCHEDULE_FILE:-$(pwd)/instance/celerybeat-schedule}"
fi

mkdir -p "$EXPORT_DIR" "$(dirname "$CELERY_BEAT_SCHEDULE_FILE")"

export FLASK_DEBUG=false

# Initialize database schema and initial admin account before starting workers
python3 -c "import app"

celery -A celery_app.celery_app worker \
  --loglevel="${CELERY_LOG_LEVEL:-info}" \
  --concurrency="${CELERY_CONCURRENCY:-2}" &
WORKER_PID=$!

celery -A celery_app.celery_app beat \
  --loglevel="${CELERY_LOG_LEVEL:-info}" \
  --schedule="$CELERY_BEAT_SCHEDULE_FILE" &
BEAT_PID=$!

gunicorn \
  --bind "0.0.0.0:${PORT:-5000}" \
  --workers "${GUNICORN_WORKERS:-2}" \
  --threads "${GUNICORN_THREADS:-4}" \
  --timeout "${GUNICORN_TIMEOUT:-120}" \
  --preload \
  app:app &
WEB_PID=$!

cleanup() {
  kill -TERM "$WEB_PID" "$WORKER_PID" "$BEAT_PID" 2>/dev/null || true
  wait "$WEB_PID" "$WORKER_PID" "$BEAT_PID" 2>/dev/null || true
}

trap cleanup SIGINT SIGTERM

wait -n "$WEB_PID" "$WORKER_PID" "$BEAT_PID"
EXIT_CODE=$?
cleanup
exit "$EXIT_CODE"
