from django import template
from django.utils.safestring import mark_safe
from django.utils.translation import get_language

from portfolio.icons import ICONS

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


@register.simple_tag
def icon(name: str, size: int = 18):
    """Inline SVG from portfolio.icons; decorative, so hidden from assistive tech."""
    return mark_safe(  # noqa: S308 — static, trusted SVG markup
        f'<svg class="icon" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        f"{ICONS.get(name, ICONS['layers'])}</svg>"
    )
