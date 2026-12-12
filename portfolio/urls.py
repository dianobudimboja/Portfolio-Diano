from django.urls import path
from django.utils.translation import gettext_lazy as _

from . import views

app_name = "portfolio"

urlpatterns = [
    path("", views.home, name="home"),
    path(_("projectos/<slug:slug>/"), views.project_detail, name="project"),
]
