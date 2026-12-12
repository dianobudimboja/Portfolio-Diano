"""Vercel serverless entry point (WSGI)."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "diano_portfolio.settings")

import django

django.setup()

from django.conf import settings  # noqa: E402

if settings.EPHEMERAL_DATABASE and not Path(settings.DATABASES["default"]["NAME"]).exists():
    # Preview deployments (and production without a database) build their own
    # throwaway SQLite database from the versioned content on cold start.
    from django.core.management import call_command

    call_command("migrate", interactive=False, verbosity=0)
    call_command("sync_content", verbosity=0)

from django.core.wsgi import get_wsgi_application  # noqa: E402

app = get_wsgi_application()
