#!/bin/bash
# Vercel static build step: collect static files and, on production deploys
# only, apply migrations and sync content into the production database.
# Preview builds never touch the production database (see settings.py).
set -euo pipefail

python3 -m pip install --break-system-packages --disable-pip-version-check -q -r requirements.txt
python3 manage.py sync_content --check
python3 manage.py collectstatic --noinput -v 0

if [ "${VERCEL_ENV:-}" = "production" ] && [ -n "${DATABASE_URL:-}" ]; then
  python3 manage.py migrate --noinput
  python3 manage.py sync_content
else
  echo "Skipping migrate/sync_content (VERCEL_ENV=${VERCEL_ENV:-unset})."
fi
