"""Load and validate content/portfolio.yaml, then mirror it into the database."""

from pathlib import Path

import yaml
from django.conf import settings
from django.contrib.sites.models import Site
from django.db import transaction

from .icons import ICONS
from .models import Experience, Project, Recognition, SkillGroup

CONTENT_FILE = Path(settings.BASE_DIR) / "content" / "portfolio.yaml"

REQUIRED = {
    "projects": {"slug", "name", "status", "year", "domain_pt", "summary_pt"},
    "experience": {"kind", "organisation", "title_pt"},
    "skills": {"name_pt", "items"},
    "recognition": {"kind", "event", "result_pt"},
}


class ContentError(ValueError):
    pass


def load(path: Path = CONTENT_FILE) -> dict:
    with open(path, encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    for section, required in REQUIRED.items():
        for index, entry in enumerate(data.get(section, [])):
            missing = required - entry.keys()
            if missing:
                raise ContentError(f"{section}[{index}] is missing: {', '.join(sorted(missing))}")
    statuses = {choice for choice, _ in Project.Status.choices}
    slugs = [p["slug"] for p in data.get("projects", [])]
    if len(slugs) != len(set(slugs)):
        raise ContentError("Project slugs must be unique.")
    for section in ("projects", "skills"):
        for entry in data.get(section, []):
            if entry.get("icon") and entry["icon"] not in ICONS:
                raise ContentError(f"Unknown icon {entry['icon']!r} in {section}")
    for project in data.get("projects", []):
        if project["status"] not in statuses:
            raise ContentError(f"Unknown status {project['status']!r} for project {project['slug']!r}")
    return data


def _fields(model, entry: dict, order: int) -> dict:
    names = {f.name for f in model._meta.get_fields() if f.concrete and not f.primary_key}
    unknown = set(entry) - names
    if unknown:
        raise ContentError(f"{model.__name__}: unknown fields {', '.join(sorted(unknown))}")
    values = {key: ("" if value is None else value) for key, value in entry.items()}
    values["order"] = order
    return values


@transaction.atomic
def sync(data: dict) -> dict:
    """Replace all content rows with the YAML content. Returns row counts."""
    counts = {}

    seen = []
    for order, entry in enumerate(data.get("projects", []), start=1):
        fields = _fields(Project, entry, order)
        slug = fields.pop("slug")
        Project.objects.update_or_create(slug=slug, defaults=fields)
        seen.append(slug)
    Project.objects.exclude(slug__in=seen).delete()
    counts["projects"] = len(seen)

    for model, section in ((Experience, "experience"), (SkillGroup, "skills"), (Recognition, "recognition")):
        model.objects.all().delete()
        model.objects.bulk_create(
            [model(**_fields(model, entry, order)) for order, entry in enumerate(data.get(section, []), start=1)]
        )
        counts[section] = model.objects.count()

    domain = settings.SITE_URL.split("://", 1)[-1]
    Site.objects.update_or_create(id=settings.SITE_ID, defaults={"domain": domain, "name": "Diano C. Budimbo Já"})
    return counts
