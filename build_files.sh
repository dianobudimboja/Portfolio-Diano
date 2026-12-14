#!/bin/bash
# Vercel static build step: collect static files and, on production deploys
# only, apply database migrations. Portfolio content is managed in /gestao/ so
# production deploys never overwrite database edits with content/portfolio.yaml.
# Preview builds never touch the production database (see settings.py).
set -euo pipefail

python3 -m pip install --break-system-packages --disable-pip-version-check -q -r requirements.txt
python3 manage.py sync_content --check
python3 manage.py collectstatic --noinput -v 0

if [ "${VERCEL_ENV:-}" = "production" ] && [ -n "${DATABASE_URL:-}" ]; then
  python3 manage.py migrate --noinput
else
  echo "Skipping migrate (VERCEL_ENV=${VERCEL_ENV:-unset})."
fi
