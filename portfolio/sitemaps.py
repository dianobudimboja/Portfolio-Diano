from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Project


class _BaseSitemap(Sitemap):
    """Emits every page in both languages with hreflang alternates."""

    protocol = "https"
    i18n = True
    alternates = True
    x_default = True

    def get_domain(self, site=None):
        return settings.SITE_URL.split("://", 1)[-1]


class StaticViewSitemap(_BaseSitemap):
    priority = 1.0
    changefreq = "monthly"

    def items(self):
        return ["portfolio:home"]

    def location(self, item):
        return reverse(item)


class ProjectSitemap(_BaseSitemap):
    priority = 0.7
    changefreq = "monthly"

    def items(self):
        return Project.objects.all()
