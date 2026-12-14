from django.conf import settings
from django.urls import reverse, translate_url
from django.utils.translation import get_language

from .middleware import THEME_SCRIPT

PERSON = {
    "name": "Diano C. Budimbo Já",
    "short_name": "Diano Budimbo Já",
    "email": "diano.budimboja@gmail.com",
    "phone": "+244 940 398 484",
    "phone_href": "+244940398484",
    "city": "Luanda",
    "country": "Angola",
    "github": "https://github.com/dianobudimboja",
    "linkedin": "https://www.linkedin.com/in/dianobudimboja",
    "youtube": "https://www.youtube.com/@cientificando17",
    "cientificando": "https://cientificando.vercel.app",
}


def site(request):
    """Values shared by every template: identity, SEO base and language switch."""
    lang = (get_language() or "pt")[:2]
    other = "en" if lang == "pt" else "pt"
    path = request.path
    return {
        "person": PERSON,
        "site_url": settings.SITE_URL,
        "lang": lang,
        "other_lang": other,
        "other_lang_url": translate_url(path, other),
        "alternate_urls": {code: settings.SITE_URL + translate_url(path, code) for code, _ in settings.LANGUAGES},
        "canonical_url": settings.SITE_URL + path,
        "theme_script": THEME_SCRIPT,
        "cv_static_path": f"portfolio/files/Diano_Budimbo_Ja_CV_{lang.upper()}.pdf",
        "cv_url": reverse("cv_download", kwargs={"lang": lang}),
    }
