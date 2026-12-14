from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from portfolio import views
from portfolio.sitemaps import ProjectSitemap, StaticViewSitemap

sitemaps = {"pages": StaticViewSitemap, "projects": ProjectSitemap}

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("cv/<str:lang>/", views.cv_download, name="cv_download"),
    path("foto/", views.portrait_image, name="portrait_image"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", views.robots_txt, name="robots"),
    path("llms.txt", views.llms_txt, name="llms"),
]

urlpatterns += i18n_patterns(
    path("", include("portfolio.urls")),
    prefix_default_language=False,
)

handler404 = "portfolio.views.page_not_found"
handler500 = "portfolio.views.server_error"
