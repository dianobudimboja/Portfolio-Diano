"""Domain models.

Portfolio content (projects, experience, skills, recognition) is authored in
``content/portfolio.yaml`` and synchronised into the database on every
production deploy by ``manage.py sync_content``. The YAML file is the single
source of truth; the database is a query-friendly projection of it.

Contact messages are the only user-generated data and are never touched by
the sync.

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
    repo_url = models.URLField(blank=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("portfolio:project", kwargs={"slug": self.slug})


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
