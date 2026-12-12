"""Replace the v1 content models with the bilingual, content-as-code models.

The old content tables held data that is now authored in content/portfolio.yaml
and re-created by `manage.py sync_content`, so they are dropped. Contact
messages are user data and are preserved (only gain a `language` column).
"""

from django.conf import settings
from django.db import migrations, models


def set_site_domain(apps, schema_editor):
    Site = apps.get_model("sites", "Site")
    domain = settings.SITE_URL.split("://", 1)[-1]
    Site.objects.update_or_create(id=settings.SITE_ID, defaults={"domain": domain, "name": "Diano C. Budimbo Já"})


class Migration(migrations.Migration):
    dependencies = [
        ("portfolio", "0002_set_site_domain"),
        ("sites", "0002_alter_domain_unique"),
    ]

    operations = [
        migrations.DeleteModel(name="Certificate"),
        migrations.DeleteModel(name="Program"),
        migrations.DeleteModel(name="Project"),
        migrations.DeleteModel(name="Skill"),
        migrations.DeleteModel(name="Statistic"),
        migrations.DeleteModel(name="TimelineEvent"),
        migrations.CreateModel(
            name="Experience",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "kind",
                    models.CharField(
                        choices=[("work", "Experiência"), ("education", "Formação")],
                        max_length=20,
                    ),
                ),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("organisation", models.CharField(max_length=120)),
                ("location", models.CharField(blank=True, max_length=120)),
                ("start", models.CharField(blank=True, max_length=20)),
                (
                    "end",
                    models.CharField(
                        blank=True, help_text="Empty means ongoing.", max_length=20
                    ),
                ),
                ("title_pt", models.CharField(max_length=160)),
                ("title_en", models.CharField(blank=True, max_length=160)),
                ("description_pt", models.TextField(blank=True)),
                ("description_en", models.TextField(blank=True)),
                ("points_pt", models.JSONField(blank=True, default=list)),
                ("points_en", models.JSONField(blank=True, default=list)),
            ],
            options={
                "ordering": ["order"],
            },
        ),
        migrations.CreateModel(
            name="Project",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("slug", models.SlugField(max_length=80, unique=True)),
                ("name", models.CharField(max_length=80)),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("featured", models.BooleanField(default=True)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("production", "Em produção"),
                            ("beta", "Beta fechado"),
                            ("development", "Em desenvolvimento"),
                            ("prototype", "Protótipo"),
                            ("academic", "Académico"),
                        ],
                        max_length=20,
                    ),
                ),
                (
                    "year",
                    models.CharField(help_text="e.g. 2026 or 2024–2026", max_length=20),
                ),
                ("organisation", models.CharField(blank=True, max_length=80)),
                ("domain_pt", models.CharField(max_length=80)),
                ("domain_en", models.CharField(blank=True, max_length=80)),
                ("summary_pt", models.CharField(max_length=240)),
                ("summary_en", models.CharField(blank=True, max_length=240)),
                ("problem_pt", models.TextField(blank=True)),
                ("problem_en", models.TextField(blank=True)),
                ("solution_pt", models.TextField(blank=True)),
                ("solution_en", models.TextField(blank=True)),
                ("role_pt", models.CharField(blank=True, max_length=200)),
                ("role_en", models.CharField(blank=True, max_length=200)),
                ("highlights_pt", models.JSONField(blank=True, default=list)),
                ("highlights_en", models.JSONField(blank=True, default=list)),
                ("recognition_pt", models.CharField(blank=True, max_length=160)),
                ("recognition_en", models.CharField(blank=True, max_length=160)),
                ("stack", models.JSONField(blank=True, default=list)),
                ("live_url", models.URLField(blank=True)),
                ("repo_url", models.URLField(blank=True)),
            ],
            options={
                "ordering": ["order", "name"],
            },
        ),
        migrations.CreateModel(
            name="Recognition",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "kind",
                    models.CharField(
                        choices=[
                            ("award", "Prémio"),
                            ("programme", "Programa"),
                            ("certificate", "Certificação"),
                        ],
                        max_length=20,
                    ),
                ),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("year", models.CharField(blank=True, max_length=10)),
                ("event", models.CharField(max_length=120)),
                ("result_pt", models.CharField(max_length=120)),
                ("result_en", models.CharField(blank=True, max_length=120)),
                ("project", models.CharField(blank=True, max_length=80)),
            ],
            options={
                "ordering": ["order"],
            },
        ),
        migrations.CreateModel(
            name="SkillGroup",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("name_pt", models.CharField(max_length=80)),
                ("name_en", models.CharField(blank=True, max_length=80)),
                (
                    "items",
                    models.JSONField(
                        default=list, help_text="Tools used in day-to-day work."
                    ),
                ),
                (
                    "learning",
                    models.JSONField(
                        blank=True,
                        default=list,
                        help_text="Tools currently being deepened.",
                    ),
                ),
            ],
            options={
                "ordering": ["order"],
            },
        ),
            migrations.AddField(
            model_name="contactmessage",
            name="language",
            field=models.CharField(blank=True, max_length=5),
        ),
        migrations.RunPython(set_site_domain, migrations.RunPython.noop),
    ]
