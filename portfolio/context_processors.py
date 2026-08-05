from django.conf import settings


def site_meta(request):
    """Default SEO/meta values available in every template.

    Individual views can override any of these by adding the same
    keys to their own context (e.g. a project detail page sets its
    own `meta_title` and `meta_description`).
    """
    return {
        'site_url': settings.SITE_URL,
        'site_name': settings.SITE_NAME,
        'default_meta_title': (
            'Diano C. Budimbo Já — Backend Developer, Software Engineer & AI'
        ),
        'default_meta_description': (
            'Portfolio of Diano C. Budimbo Já, a Computer Science student and '
            'backend developer from Angola specializing in Python, Django, '
            'Flask, software architecture and applied Artificial Intelligence.'
        ),
        'default_og_image': f'{settings.STATIC_URL}portfolio/images/profile.jpg',
        'canonical_path': request.path,
    }
