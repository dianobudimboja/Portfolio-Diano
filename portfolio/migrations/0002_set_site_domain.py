from django.conf import settings
from django.db import migrations


def set_site_domain(apps, schema_editor):
    Site = apps.get_model('sites', 'Site')
    domain = settings.SITE_URL.replace('https://', '').replace('http://', '').rstrip('/')
    Site.objects.update_or_create(
        id=getattr(settings, 'SITE_ID', 1),
        defaults={'domain': domain, 'name': 'Diano C. Budimbo Já'}
    )


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('portfolio', '0001_initial'),
        ('sites', '0002_alter_domain_unique'),
    ]

    operations = [
        migrations.RunPython(set_site_domain, noop),
    ]
