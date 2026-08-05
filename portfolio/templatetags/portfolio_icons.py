from django import template
from django.utils.safestring import mark_safe

register = template.Library()

# Minimal outline-style icon set (24x24 viewBox, stroke-based, currentColor).
# Deliberately generic/geometric rather than brand logos — used only to link
# out to GitHub/LinkedIn/etc, not to represent those brands visually.
ICONS = {
    'download': '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    'code': '<path d="m9 6-6 6 6 6"/><path d="m15 6 6 6-6 6"/>',
    'link-out': '<path d="M14 3h7v7"/><path d="M21 3 10 14"/><path d="M21 14v5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h5"/>',
    'mail': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>',
    'map-pin': '<path d="M12 21s7-6.5 7-12a7 7 0 1 0-14 0c0 5.5 7 12 7 12Z"/><circle cx="12" cy="9" r="2.5"/>',
    'menu': '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
    'close': '<path d="m6 6 12 12"/><path d="m18 6-12 12"/>',
    'arrow-right': '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    'terminal': '<path d="m4 17 6-5-6-5"/><path d="M12 19h8"/>',
    'layers': '<path d="M12 2 2 7l10 5 10-5-10-5Z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    'cpu': '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2"/><path d="M9 2v2"/><path d="M15 20v2"/><path d="M9 20v2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M2 15h2"/><path d="M2 9h2"/>',
    'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    'database': '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    'wrench': '<path d="M14.7 6.3a4 4 0 0 0-5.6 5.6L2 19l3 3 7.1-7.1a4 4 0 0 0 5.6-5.6l-3 3-2-2 3-3Z"/>',
    'leaf': '<path d="M11 20A7 7 0 0 1 4 13c0-4 3-9 9-11 1 6 5 7 5 11a7 7 0 0 1-7 7Z"/><path d="M4 13c4 0 7 3 7 7"/>',
    'activity': '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    'wallet': '<path d="M20 12V8a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/><path d="M18 12a2 2 0 0 0 0 4h2v-4Z"/><path d="M18 8V6a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v1"/>',
    'flask': '<path d="M9 2v6L4 18a2 2 0 0 0 1.8 3h12.4A2 2 0 0 0 20 18l-5-10V2"/><path d="M8.5 2h7"/><path d="M6.5 13h11"/>',
    'award': '<circle cx="12" cy="8" r="6"/><path d="m9 13.5-1.5 7L12 18l4.5 2.5-1.5-7"/>',
    'users': '<path d="M17 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9"/><path d="M16 3.1a4 4 0 0 1 0 7.8"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
}


@register.simple_tag
def icon(name, size=18, css_class='icon'):
    """Render an inline SVG icon by name. Usage: {% icon 'mail' size=16 %}"""
    body = ICONS.get(name, '')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" class="{css_class}" aria-hidden="true">{body}</svg>'
    )
    return mark_safe(svg)
