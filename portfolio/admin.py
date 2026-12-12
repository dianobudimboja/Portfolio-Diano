from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import ContactMessage, Experience, Project, Recognition, SkillGroup

admin.site.site_header = "Diano C. Budimbo Já — Gestão"
admin.site.site_title = "Gestão do portefólio"
admin.site.index_title = _("Painel")


class ContentAdmin(admin.ModelAdmin):
    """Read-only view of synced content.

    Content is versioned in content/portfolio.yaml and synchronised on deploy,
    so edits made here would be overwritten. Change the YAML file instead.
    """

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Project)
class ProjectAdmin(ContentAdmin):
    list_display = ("name", "status", "year", "organisation", "featured", "order")
    list_filter = ("status", "featured")
    search_fields = ("name", "summary_pt", "summary_en")


@admin.register(Experience)
class ExperienceAdmin(ContentAdmin):
    list_display = ("title_pt", "organisation", "kind", "start", "end", "order")
    list_filter = ("kind",)


@admin.register(SkillGroup)
class SkillGroupAdmin(ContentAdmin):
    list_display = ("name_pt", "order")


@admin.register(Recognition)
class RecognitionAdmin(ContentAdmin):
    list_display = ("event", "result_pt", "year", "kind", "order")
    list_filter = ("kind",)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "language", "created_at", "is_read")
    list_filter = ("is_read", "language", "created_at")
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("name", "email", "subject", "message", "language", "created_at")
    list_editable = ("is_read",)
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False
