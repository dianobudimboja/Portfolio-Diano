from pathlib import Path

from django import forms
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .icons import ICONS
from .models import ContactMessage, CVDocument, Experience, PortraitPhoto, Project, Recognition, SkillGroup

admin.site.site_header = "Diano C. Budimbo Já — Gestão"
admin.site.site_title = "Gestão do portefólio"
admin.site.index_title = _("Painel")

MAX_CV_BYTES = 4 * 1024 * 1024  # keep safely below Vercel's 4.5 MB payload limit
ICON_CHOICES = [(name, name) for name in sorted(ICONS)]


def _detect_pdf_type(raw: bytes) -> str | None:
    return "application/pdf" if raw.startswith(b"%PDF-") else None


def _detect_image_type(raw: bytes) -> str | None:
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    return None


class IconChoiceMixin:
    """Render ``icon`` as a select dropdown of valid SVG icon keys."""

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "icon":
            return forms.ChoiceField(
                choices=ICON_CHOICES,
                label=db_field.verbose_name,
                initial=db_field.default,
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)


class _BinaryUploadAdminForm(forms.ModelForm):
    """Shared validation and persistence for binary files stored in PostgreSQL."""

    upload_field_name = ""
    missing_upload_error = _("Carregue um ficheiro.")
    invalid_format_error = _("Formato de ficheiro inválido.")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["filename"].required = False
        self.fields["filename"].help_text = _("Opcional: preenchido automaticamente com o nome do ficheiro carregado.")
        self._uploaded_bytes: bytes | None = None
        self._detected_content_type: str | None = None

    def detect_content_type(self, raw: bytes) -> str | None:
        raise NotImplementedError

    def clean(self):
        cleaned = super().clean()
        upload = cleaned.get(self.upload_field_name)
        if upload is None:
            if not self.instance.pk:
                self.add_error(self.upload_field_name, self.missing_upload_error)
            return cleaned

        if upload.size > MAX_CV_BYTES:
            self.add_error(self.upload_field_name, _("O ficheiro excede o limite de 4 MB."))
            return cleaned

        raw = upload.read()
        detected = self.detect_content_type(raw)
        if not detected:
            self.add_error(self.upload_field_name, self.invalid_format_error)
            return cleaned

        self._uploaded_bytes = raw
        self._detected_content_type = detected
        uploaded_name = Path(upload.name).name
        if not cleaned.get("filename") or "filename" not in self.changed_data:
            cleaned["filename"] = uploaded_name
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self._uploaded_bytes is not None:
            instance.data = self._uploaded_bytes
            instance.file_size = len(self._uploaded_bytes)
            if hasattr(instance, "content_type") and self._detected_content_type:
                instance.content_type = self._detected_content_type
        if commit:
            instance.save()
        return instance


class CVDocumentAdminForm(_BinaryUploadAdminForm):
    upload_field_name = "pdf_file"
    missing_upload_error = _("Carregue um ficheiro PDF.")
    invalid_format_error = _("O ficheiro enviado não é um PDF válido.")

    pdf_file = forms.FileField(
        label=_("Ficheiro CV (PDF)"),
        required=False,
        widget=forms.ClearableFileInput(attrs={"accept": "application/pdf,.pdf"}),
        help_text=_("Carregue um PDF (máx. 4 MB). Substitui o CV actual deste idioma."),
    )

    class Meta:
        model = CVDocument
        fields = ("language", "filename")

    def detect_content_type(self, raw: bytes) -> str | None:
        return _detect_pdf_type(raw)


class PortraitPhotoAdminForm(_BinaryUploadAdminForm):
    upload_field_name = "image_file"
    missing_upload_error = _("Carregue uma fotografia.")
    invalid_format_error = _("Envie uma imagem JPG, PNG ou WebP válida.")

    image_file = forms.FileField(
        label=_("Fotografia (JPG, PNG ou WebP)"),
        required=False,
        widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp,.jpg,.jpeg,.png,.webp"}),
        help_text=_("Carregue uma imagem até 4 MB. Apague o registo para voltar à foto original do site."),
    )

    class Meta:
        model = PortraitPhoto
        fields = ("label", "is_active", "filename")

    def detect_content_type(self, raw: bytes) -> str | None:
        return _detect_image_type(raw)


@admin.register(Project)
class ProjectAdmin(IconChoiceMixin, admin.ModelAdmin):
    list_display = ("name", "status", "year", "organisation", "featured", "order")
    list_editable = ("status", "featured", "order")
    list_filter = ("status", "featured")
    search_fields = ("name", "slug", "summary_pt", "summary_en")
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        (
            None,
            {"fields": ("name", "slug", "icon", "status", "year", "organisation", "featured", "order")},
        ),
        (
            _("Links"),
            {"fields": ("live_url", "live_label_pt", "live_label_en", "repo_url")},
        ),
        (
            _("Conteúdo (PT / EN)"),
            {
                "fields": (
                    "domain_pt",
                    "domain_en",
                    "summary_pt",
                    "summary_en",
                    "role_pt",
                    "role_en",
                    "problem_pt",
                    "problem_en",
                    "solution_pt",
                    "solution_en",
                    "highlights_pt",
                    "highlights_en",
                    "recognition_pt",
                    "recognition_en",
                    "stack",
                )
            },
        ),
    )


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("title_pt", "organisation", "kind", "start", "end", "order")
    list_editable = ("order",)
    list_filter = ("kind",)


@admin.register(SkillGroup)
class SkillGroupAdmin(IconChoiceMixin, admin.ModelAdmin):
    list_display = ("name_pt", "order")
    list_editable = ("order",)


@admin.register(Recognition)
class RecognitionAdmin(admin.ModelAdmin):
    list_display = ("event", "result_pt", "year", "kind", "order")
    list_editable = ("order",)
    list_filter = ("kind",)


@admin.register(CVDocument)
class CVDocumentAdmin(admin.ModelAdmin):
    form = CVDocumentAdminForm
    fields = ("language", "pdf_file", "filename", "formatted_size", "updated_at", "download_link")
    readonly_fields = ("formatted_size", "updated_at", "download_link")
    list_display = ("language", "filename", "formatted_size", "updated_at", "download_link")

    @admin.display(description=_("Tamanho"))
    def formatted_size(self, obj):
        return f"{obj.file_size / 1024:.1f} KB" if obj.file_size else "—"

    @admin.display(description=_("Pré-visualização"))
    def download_link(self, obj):
        if not obj.pk:
            return "—"
        return format_html(
            '<a href="{}" target="_blank" rel="noopener">{}</a>',
            reverse("cv_download", kwargs={"lang": obj.language}),
            _("Descarregar PDF"),
        )


@admin.register(PortraitPhoto)
class PortraitPhotoAdmin(admin.ModelAdmin):
    form = PortraitPhotoAdminForm
    fields = ("label", "is_active", "image_file", "filename", "formatted_size", "updated_at", "preview")
    readonly_fields = ("formatted_size", "updated_at", "preview")
    list_display = ("label", "filename", "formatted_size", "is_active", "updated_at", "preview")
    list_editable = ("is_active",)

    @admin.display(description=_("Tamanho"))
    def formatted_size(self, obj):
        return f"{obj.file_size / 1024:.1f} KB" if obj.file_size else "—"

    @admin.display(description=_("Pré-visualização"))
    def preview(self, obj):
        if not obj.pk or not obj.is_active:
            return "—"
        url = f"{reverse('portrait_image')}?v={int(obj.updated_at.timestamp())}"
        return format_html(
            '<img src="{}" alt="{}" style="max-height:64px;border-radius:6px;object-fit:cover;">',
            url,
            obj.label,
        )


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
