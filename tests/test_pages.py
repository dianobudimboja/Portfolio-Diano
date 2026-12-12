import pytest
from django.urls import reverse
from django.utils import translation

from portfolio.models import Project

pytestmark = pytest.mark.django_db


def test_home_portuguese(client, content):
    response = client.get("/")
    assert response.status_code == 200
    html = response.content.decode()
    assert '<html lang="pt-AO"' in html
    assert "Diano C.<br>Budimbo Já" in html
    assert "Projectos" in html
    for project in Project.objects.filter(featured=True):
        assert project.name in html


def test_home_english(client, content):
    response = client.get("/en/")
    assert response.status_code == 200
    html = response.content.decode()
    assert '<html lang="en"' in html
    assert "Projects" in html
    assert "Available for Full Stack and Backend roles" in html


def test_seo_tags(client, content, settings):
    html = client.get("/").content.decode()
    assert f'<link rel="canonical" href="{settings.SITE_URL}/">' in html
    assert 'hreflang="en"' in html and 'hreflang="x-default"' in html
    assert '"@type": "Person"' in html
    assert "og-pt.jpg" in html


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_every_project_page_renders(client, content, lang):
    for project in Project.objects.all():
        with translation.override(lang):
            url = project.get_absolute_url()
        response = client.get(url)
        assert response.status_code == 200, url
        assert project.name in response.content.decode()


def test_project_urls_are_translated(content):
    with translation.override("pt"):
        assert reverse("portfolio:project", kwargs={"slug": "lusona"}) == "/projectos/lusona/"
    with translation.override("en"):
        assert reverse("portfolio:project", kwargs={"slug": "lusona"}) == "/en/projects/lusona/"


def test_unknown_project_is_404(client, content):
    assert client.get("/projectos/nao-existe/").status_code == 404


def test_sitemap_lists_both_languages(client, content):
    xml = client.get("/sitemap.xml").content.decode()
    assert "/en/projects/lusona/" in xml
    assert "/projectos/lusona/" in xml


def test_robots_and_llms(client, content, settings):
    robots = client.get("/robots.txt").content.decode()
    assert f"Sitemap: {settings.SITE_URL}/sitemap.xml" in robots
    assert f"Disallow: /{settings.ADMIN_URL}" in robots
    llms = client.get("/llms.txt")
    assert llms["Content-Type"].startswith("text/plain")
    assert "Lusona" in llms.content.decode()


def test_security_headers(client, content):
    response = client.get("/")
    csp = response["Content-Security-Policy"]
    assert "default-src 'self'" in csp
    assert "'unsafe-inline'" not in csp
    assert response["X-Frame-Options"] == "DENY"
    assert "camera=()" in response["Permissions-Policy"]


def test_inline_theme_script_matches_csp_hash(client, content):
    import base64
    import hashlib
    import re

    response = client.get("/")
    script = re.search(r"<script>(.*?)</script>", response.content.decode(), re.S).group(1)
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    assert f"'sha256-{digest}'" in response["Content-Security-Policy"]


def test_admin_is_not_at_default_path(client):
    assert client.get("/admin/").status_code == 404


def test_status_filters_render_with_counts(client, content):
    html = client.get("/").content.decode()
    assert "data-filters hidden" in html  # revealed by JS; without JS every project shows
    assert 'data-filter="development"' in html
    assert 'data-status="production"' in html


def test_local_time_and_copy_button(client, content):
    html = client.get("/en/").content.decode()
    assert "data-clock" in html and "in Luanda" in html
    assert 'data-copy="diano.budimboja@gmail.com"' in html
