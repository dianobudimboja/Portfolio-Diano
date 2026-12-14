"""Domain models.

Portfolio content (projects, experience, skills, recognition) can be seeded
from ``content/portfolio.yaml`` via ``manage.py sync_content`` and managed
directly in the Django admin (``/gestao/``).

Contact messages and uploaded CV PDFs live exclusively in the database and are
never touched by ``sync_content``.

Every human-readable field exists in Portuguese (``*_pt``) and English
(``*_en``); :class:`Localized` resolves the active language at render time.
"""

from django.db import models
from django.urls import reverse
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _


class Localized(models.Model):
    """Adds ``obj.t('field')`` — the field in the active language, falling back to Portuguese."""

    class Meta:
        abstract = True

    def t(self, field: str):
        lang = (get_language() or "pt")[:2]
        value = getattr(self, f"{field}_{lang}", None)
        return value if value else getattr(self, f"{field}_pt")


class Project(Localized):
    class Status(models.TextChoices):
        PRODUCTION = "production", _("Em produção")
        BETA = "beta", _("Beta fechado")
        DEVELOPMENT = "development", _("Em desenvolvimento")
        PROTOTYPE = "prototype", _("Protótipo")
        ACADEMIC = "academic", _("Académico")

    slug = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=40, default="layers")
    order = models.PositiveSmallIntegerField(default=0)
    featured = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=Status.choices)
    year = models.CharField(max_length=20, help_text="e.g. 2026 or 2024–2026")
    organisation = models.CharField(max_length=80, blank=True)

    domain_pt = models.CharField(max_length=80)
    domain_en = models.CharField(max_length=80, blank=True)
    summary_pt = models.CharField(max_length=240)
    summary_en = models.CharField(max_length=240, blank=True)
    problem_pt = models.TextField(blank=True)
    problem_en = models.TextField(blank=True)
    solution_pt = models.TextField(blank=True)
    solution_en = models.TextField(blank=True)
    role_pt = models.CharField(max_length=200, blank=True)
    role_en = models.CharField(max_length=200, blank=True)
    highlights_pt = models.JSONField(default=list, blank=True)
    highlights_en = models.JSONField(default=list, blank=True)
    recognition_pt = models.CharField(max_length=160, blank=True)
    recognition_en = models.CharField(max_length=160, blank=True)

    stack = models.JSONField(default=list, blank=True)
    live_url = models.URLField(blank=True)
    live_label_pt = models.CharField(
        _("Texto do botão (PT)"),
        max_length=60,
        blank=True,
        help_text=_("Ex.: Abrir na Play Store, Abrir a app, Abrir o site. Se vazio, é detectado pelo link."),
    )
    live_label_en = models.CharField(
        _("Texto do botão (EN)"),
        max_length=60,
        blank=True,
        help_text=_("Ex.: Open on Play Store, Open app, Visit the site."),
    )
    repo_url = models.URLField(blank=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("portfolio:project", kwargs={"slug": self.slug})

    @property
    def live_button_label(self) -> str:
        custom = self.t("live_label")
        if custom:
            return custom
        url = (self.live_url or "").lower()
        if "play.google.com" in url:
            return _("Abrir na Play Store")
        if "apps.apple.com" in url:
            return _("Abrir na App Store")
        return _("Abrir o site")


class Experience(Localized):
    class Kind(models.TextChoices):
        WORK = "work", _("Experiência")
        EDUCATION = "education", _("Formação")

    kind = models.CharField(max_length=20, choices=Kind.choices)
    order = models.PositiveSmallIntegerField(default=0)
    organisation = models.CharField(max_length=120)
    location = models.CharField(max_length=120, blank=True)
    start = models.CharField(max_length=20, blank=True)
    end = models.CharField(max_length=20, blank=True, help_text="Empty means ongoing.")
    title_pt = models.CharField(max_length=160)
    title_en = models.CharField(max_length=160, blank=True)
    description_pt = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    points_pt = models.JSONField(default=list, blank=True)
    points_en = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:
        return f"{self.title_pt} — {self.organisation}"

    @property
    def icon(self) -> str:
        return "graduation-cap" if self.kind == self.Kind.EDUCATION else "briefcase"


class SkillGroup(Localized):
    order = models.PositiveSmallIntegerField(default=0)
    icon = models.CharField(max_length=40, default="code")
    name_pt = models.CharField(max_length=80)
    name_en = models.CharField(max_length=80, blank=True)
    items = models.JSONField(default=list, help_text="Tools used in day-to-day work.")
    learning = models.JSONField(default=list, blank=True, help_text="Tools currently being deepened.")

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:
        return self.name_pt


class Recognition(Localized):
    class Kind(models.TextChoices):
        AWARD = "award", _("Prémio")
        PROGRAMME = "programme", _("Programa")
        CERTIFICATE = "certificate", _("Certificação")

    kind = models.CharField(max_length=20, choices=Kind.choices)
    order = models.PositiveSmallIntegerField(default=0)
    year = models.CharField(max_length=10, blank=True)
    event = models.CharField(max_length=120)
    result_pt = models.CharField(max_length=120)
    result_en = models.CharField(max_length=120, blank=True)
    project = models.CharField(max_length=80, blank=True)

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:
        return f"{self.event} — {self.result_pt}"

    @property
    def icon(self) -> str:
        return {"award": "trophy", "programme": "flag", "certificate": "badge-check"}[self.kind]


class ContactMessage(models.Model):
    name = models.CharField(_("Nome"), max_length=120)
    email = models.EmailField(_("Email"))
    subject = models.CharField(_("Assunto"), max_length=200, blank=True)
    message = models.TextField(_("Mensagem"), max_length=5000)
    language = models.CharField(max_length=5, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("mensagem de contacto")
        verbose_name_plural = _("mensagens de contacto")

    def __str__(self) -> str:
        return f"{self.name} <{self.email}> — {self.created_at:%Y-%m-%d}"


class CVDocument(models.Model):
    """Uploaded CV PDF stored in the database so updates persist on serverless hosts."""

    class Language(models.TextChoices):
        PT = "pt", _("Português")
        EN = "en", _("English")

    language = models.CharField(_("Idioma"), max_length=5, choices=Language.choices, unique=True)
    filename = models.CharField(_("Nome do ficheiro"), max_length=255)
    file_size = models.PositiveIntegerField(_("Tamanho (bytes)"), default=0, editable=False)
    data = models.BinaryField(editable=False)
    updated_at = models.DateTimeField(_("Actualizado em"), auto_now=True)

    class Meta:
        ordering = ["language"]
        verbose_name = _("CV (PDF)")
        verbose_name_plural = _("CVs (PDF)")

    def __str__(self) -> str:
        return f"CV ({self.get_language_display()}) — {self.filename}"


class PortraitPhoto(models.Model):
    """Uploaded portrait photo stored in the database so updates persist on serverless hosts."""

    label = models.CharField(_("Descrição"), max_length=120, default="Retrato principal")
    is_active = models.BooleanField(_("Activa"), default=True)
    filename = models.CharField(_("Nome do ficheiro"), max_length=255)
    content_type = models.CharField(max_length=50, default="image/jpeg", editable=False)
    file_size = models.PositiveIntegerField(_("Tamanho (bytes)"), default=0, editable=False)
    data = models.BinaryField(editable=False)
    updated_at = models.DateTimeField(_("Actualizada em"), auto_now=True)

    class Meta:
        ordering = ["-is_active", "-updated_at"]
        verbose_name = _("fotografia de perfil")
        verbose_name_plural = _("fotografias de perfil")

    def __str__(self) -> str:
        return f"{self.label} ({self.filename})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_active:
            PortraitPhoto.objects.exclude(pk=self.pk).filter(is_active=True).update(is_active=False)
