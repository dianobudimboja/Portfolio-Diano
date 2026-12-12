import base64
import hashlib

from django.conf import settings

# The only inline script is the theme bootstrap rendered in base.html. It must
# run before first paint to avoid a light/dark flash, so it is inlined and
# allowed by its hash rather than by 'unsafe-inline'.
THEME_SCRIPT = (
    "(function(){var t;try{t=localStorage.getItem('theme')}catch(e){}"
    "if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';"
    "document.documentElement.dataset.theme=t})()"
)
THEME_SCRIPT_HASH = "'sha256-" + base64.b64encode(hashlib.sha256(THEME_SCRIPT.encode()).digest()).decode() + "'"

CONTENT_SECURITY_POLICY = "; ".join(
    [
        "default-src 'self'",
        f"script-src 'self' {THEME_SCRIPT_HASH}",
        "style-src 'self'",
        "img-src 'self' data:",
        "font-src 'self'",
        "connect-src 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
        "base-uri 'self'",
        "object-src 'none'",
    ]
)


class SecurityHeadersMiddleware:
    """Adds a Content-Security-Policy and a restrictive Permissions-Policy.

    The admin is excluded from CSP because Django's admin ships inline scripts.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.admin_prefix = "/" + settings.ADMIN_URL.strip("/")

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), interest-cohort=()")
        if not request.path.startswith(self.admin_prefix):
            response.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        return response
