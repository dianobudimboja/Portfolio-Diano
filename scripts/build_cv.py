"""Render the CV (PT and EN) from the portfolio content and print it to PDF.

    pip install playwright && playwright install chromium
    python scripts/build_cv.py

Outputs static/portfolio/files/Diano_Budimbo_Ja_CV_PT.pdf and _EN.pdf, so the
CV linked on the site always matches content/portfolio.yaml.
"""

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "diano_portfolio.settings")
os.environ["DJANGO_PLAIN_STATIC"] = "1"

import django

django.setup()

from django.conf import settings
from django.core.management import call_command
from django.template.loader import render_to_string
from django.utils import translation
from playwright.sync_api import sync_playwright

from portfolio.context_processors import PERSON
from portfolio.models import Experience, Project, Recognition, SkillGroup

OUT = ROOT / "static" / "portfolio" / "files"
FONT = (ROOT / "static" / "portfolio" / "fonts" / "plex-sans-var.woff2").as_uri()


# Projects shown on the CV: everything featured plus anything with a distinction.
def cv_projects():
    return [p for p in Project.objects.all() if p.featured or p.recognition_pt or p.slug == "taskforge"]


def render(lang: str) -> str:
    with translation.override(lang):
        return render_to_string(
            "portfolio/cv.html",
            {
                "lang": lang,
                "person": PERSON,
                "site_url": settings.SITE_URL,
                "font_url": FONT,
                "skill_groups": SkillGroup.objects.all(),
                "experience": Experience.objects.filter(kind="work"),
                "education": Experience.objects.filter(kind="education"),
                "projects": cv_projects(),
                "recognition": Recognition.objects.exclude(kind="certificate"),
                "certificates": Recognition.objects.filter(kind="certificate"),
            },
        )


def main() -> None:
    call_command("migrate", verbosity=0)
    call_command("sync_content", verbosity=0)
    OUT.mkdir(parents=True, exist_ok=True)
    # Render with Django before Playwright starts its event loop (the ORM is sync-only).
    documents = {lang: render(lang) for lang in ("pt", "en")}
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        chrome = os.environ.get("CHROME_PATH")
        browser = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
        page = browser.new_page()
        for lang, document in documents.items():
            html = Path(tmp) / f"cv-{lang}.html"
            html.write_text(document, encoding="utf-8")
            page.goto(html.as_uri())
            page.wait_for_load_state("networkidle")
            target = OUT / f"Diano_Budimbo_Ja_CV_{lang.upper()}.pdf"
            page.pdf(path=str(target), format="A4", print_background=True, prefer_css_page_size=True)
            print(f"wrote {target.relative_to(ROOT)}")
            if lang == "pt":  # legacy URL kept alive for links shared before v2
                (OUT / "Diano_Budimbo_Ja_CV.pdf").write_bytes(target.read_bytes())
        browser.close()


if __name__ == "__main__":
    main()
