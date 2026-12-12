from django import template
from django.utils.translation import get_language

register = template.Library()

MONTHS = {
    "pt": ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."],
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
}
PRESENT = {"pt": "presente", "en": "present"}


def _lang() -> str:
    return (get_language() or "pt")[:2]


@register.filter
def t(obj, field: str):
    """{{ project|t:'summary' }} — a localized model field."""
    return obj.t(field)


@register.filter
def loc(value):
    """Resolve a YAML value that may be a plain string or a {pt, en} mapping."""
    if isinstance(value, dict):
        return value.get(_lang()) or value.get("pt", "")
    return value


def _month(value: str) -> str:
    if len(value) == 7 and value[4] == "-":
        year, month = value.split("-")
        return f"{MONTHS[_lang()][int(month) - 1]} {year}"
    return value


@register.simple_tag
def period(start: str, end: str) -> str:
    """'2022-07', '2024-08' -> 'jul. 2022 – ago. 2024'; empty end means ongoing."""
    if not start and not end:
        return PRESENT[_lang()].capitalize()
    return f"{_month(start)} – {_month(end) if end else PRESENT[_lang()]}"


ICONS = {
    "arrow-up-right": '<path d="M7 17 17 7"/><path d="M8 7h9v9"/>',
    "arrow-left": '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "download": '<path d="M12 4v11"/><path d="m7 10 5 5 5-5"/><path d="M5 20h14"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
    "github": '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
}


@register.simple_tag
def icon(name: str, size: int = 18):
    from django.utils.safestring import mark_safe

    return mark_safe(  # noqa: S308 — static, trusted SVG markup
        f'<svg class="icon" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        f"{ICONS[name]}</svg>"
    )
