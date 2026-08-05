from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    """Sitemap for the main (static) pages of the single-page portfolio."""
    priority = 1.0
    changefreq = 'monthly'
    protocol = 'https'

    def items(self):
        return ['portfolio:home']

    def location(self, item):
        return reverse(item)
