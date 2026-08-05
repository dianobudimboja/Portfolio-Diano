from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class SkillCategory(models.TextChoices):
    LANGUAGE = 'language', 'Programming Language'
    BACKEND = 'backend', 'Backend'
    DATABASE = 'database', 'Database'
    ENGINEERING = 'engineering', 'Software Engineering'
    AI = 'ai', 'Artificial Intelligence'
    TOOL = 'tool', 'Tool'


class Skill(models.Model):
    """A single technical skill, grouped by category and rated for display."""
    name = models.CharField(max_length=80)
    category = models.CharField(max_length=20, choices=SkillCategory.choices)
    proficiency = models.PositiveSmallIntegerField(
        default=4, help_text='1 (learning) to 5 (expert) — shown as a subtle indicator, not a bar.'
    )
    icon = models.CharField(
        max_length=30, blank=True,
        help_text='Optional icon key (unused by default — the category header icon is used instead).'
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['category', 'order', 'name']

    def __str__(self):
        return self.name


class Project(models.Model):
    """A featured project shown in the Projects section."""
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    tagline = models.CharField(max_length=200, help_text='Short one-line description shown under the title.')
    description = models.TextField(help_text='Full description, shown on hover/expand or a future project page.')
    technologies = models.CharField(max_length=300, help_text='Comma-separated, e.g. "Python, Django, REST API, SQLite"')
    icon = models.CharField(
        max_length=30, blank=True,
        help_text=(
            'Icon key shown on the project card, e.g. "leaf", "activity", '
            '"wallet", "flask", "layers", "cpu", "database". '
            'See portfolio/templatetags/portfolio_icons.py for the full list.'
        )
    )
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    image = models.ImageField(upload_to='projects/', blank=True, null=True)
    is_featured = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('portfolio:project_detail', kwargs={'slug': self.slug})

    @property
    def tech_list(self):
        return [t.strip() for t in self.technologies.split(',') if t.strip()]


class Certificate(models.Model):
    """A certificate or badge earned."""
    title = models.CharField(max_length=150)
    issuer = models.CharField(max_length=120)
    year = models.PositiveIntegerField()
    credential_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-year', 'order']

    def __str__(self):
        return f'{self.title} — {self.issuer} ({self.year})'


class TimelineEvent(models.Model):
    """A single milestone shown in the vertical career timeline."""
    year = models.CharField(max_length=20, help_text='e.g. "2023" or "2025 — Q2"')
    title = models.CharField(max_length=150)
    description = models.CharField(max_length=250, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.year}: {self.title}'


class Program(models.Model):
    """A hackathon, accelerator, or programme participated in."""
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=150, blank=True, help_text='e.g. "Winner", "Participant"')
    year = models.PositiveIntegerField(blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', '-year']

    def __str__(self):
        return self.name


class Statistic(models.Model):
    """A number shown in the stats strip, e.g. '4+ Main Projects'."""
    value = models.CharField(max_length=20, help_text='e.g. "4+", "100%"')
    label = models.CharField(max_length=80, help_text='e.g. "Main Projects"')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.value} {self.label}'


class ContactMessage(models.Model):
    """Messages submitted through the contact form."""
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} <{self.email}> — {self.created_at:%Y-%m-%d}'
