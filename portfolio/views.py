import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.staticfiles.storage import staticfiles_storage
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET

from .forms import ContactForm
from .models import CVDocument, Experience, PortraitPhoto, Project, Recognition, SkillGroup

logger = logging.getLogger(__name__)


def _client_ip(request: HttpRequest) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return forwarded.split(",")[0].strip() or request.META.get("REMOTE_ADDR", "unknown")


def _rate_limited(request: HttpRequest) -> bool:
    key = f"contact:{_client_ip(request)}"
    count = cache.get(key, 0)
    if count >= settings.CONTACT_RATE_LIMIT:
        return True
    cache.set(key, count + 1, timeout=60 * 60)
    return False


def _notify(message) -> None:
    """Best-effort email notification; the message is already stored."""
    try:
        send_mail(
            subject=f"[Portefólio] {message.subject or 'Nova mensagem'} — {message.name}",
            message=f"{message.name} <{message.email}>\n\n{message.message}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_EMAIL],
            fail_silently=False,
        )
    except Exception:
        logger.exception("Contact notification email failed")


def home(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = ContactForm(request.POST)
        if _rate_limited(request):
            form.add_error(None, _("Recebemos demasiadas mensagens deste endereço. Tente de novo dentro de uma hora."))
        elif form.is_valid():
            contact = form.save(commit=False)
            contact.language = (get_language() or "pt")[:2]
            contact.save()
            _notify(contact)
            messages.success(request, _("Mensagem enviada. Respondo normalmente em 1 a 2 dias úteis."))
            return redirect(reverse("portfolio:home") + "#contacto")
    else:
        form = ContactForm()

    featured = list(Project.objects.filter(featured=True))
    present = {p.status for p in featured}
    status_filters = [
        (value, label, sum(p.status == value for p in featured))
        for value, label in Project.Status.choices
        if value in present
    ]
    context = {
        "form": form,
        "projects": featured,
        "status_filters": status_filters if len(status_filters) > 1 else [],
        "other_projects": Project.objects.filter(featured=False),
        "experience": Experience.objects.filter(kind=Experience.Kind.WORK),
        "education": Experience.objects.filter(kind=Experience.Kind.EDUCATION),
        "skill_groups": SkillGroup.objects.all(),
        "recognition": Recognition.objects.exclude(kind=Recognition.Kind.CERTIFICATE),
        "certificates": Recognition.objects.filter(kind=Recognition.Kind.CERTIFICATE),
        "portrait": PortraitPhoto.objects.filter(is_active=True).only("id", "updated_at").first(),
    }
    status = 400 if request.method == "POST" else 200
    return render(request, "portfolio/home.html", context, status=status)


def project_detail(request: HttpRequest, slug: str) -> HttpResponse:
    project = get_object_or_404(Project, slug=slug)
    ordered = list(Project.objects.values_list("slug", flat=True))
    index = ordered.index(project.slug)
    next_project = Project.objects.get(slug=ordered[(index + 1) % len(ordered)]) if len(ordered) > 1 else None
    return render(request, "portfolio/project.html", {"project": project, "next_project": next_project})


@require_GET
def cv_download(request: HttpRequest, lang: str) -> HttpResponse:
    """Serve the CV uploaded in Admin for ``lang``, or fall back to the static PDF."""
    if lang not in {choice for choice, _ in CVDocument.Language.choices}:
        raise Http404
    cv = CVDocument.objects.filter(language=lang).first()
    if cv and cv.data:
        safe_name = cv.filename.replace('"', "").replace("\r", "").replace("\n", "").strip()
        if not safe_name:
            safe_name = f"Diano_Budimbo_Ja_CV_{lang.upper()}.pdf"
        response = HttpResponse(bytes(cv.data), content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{safe_name}"'
        response["Cache-Control"] = "no-cache"
        return response
    return redirect(staticfiles_storage.url(f"portfolio/files/Diano_Budimbo_Ja_CV_{lang.upper()}.pdf"))


@require_GET
def portrait_image(request: HttpRequest) -> HttpResponse:
    """Serve the active portrait uploaded in Admin, or fall back to the static photo."""
    portrait = PortraitPhoto.objects.filter(is_active=True).first()
    if portrait and portrait.data:
        response = HttpResponse(bytes(portrait.data), content_type=portrait.content_type or "image/jpeg")
        response["Cache-Control"] = "no-cache"
        return response
    return redirect(staticfiles_storage.url("portfolio/img/diano-800.jpg"))


@require_GET
def robots_txt(request: HttpRequest) -> HttpResponse:
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Disallow: /{settings.ADMIN_URL}",
        "",
        f"Sitemap: {settings.SITE_URL}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@require_GET
def llms_txt(request: HttpRequest) -> HttpResponse:
    """Plain-text summary for AI assistants and answer engines (llmstxt.org)."""
    return render(
        request,
        "portfolio/llms.txt",
        {"projects": Project.objects.all(), "experience": Experience.objects.all()},
        content_type="text/plain; charset=utf-8",
    )


def page_not_found(request: HttpRequest, exception=None) -> HttpResponse:
    return render(request, "404.html", status=404)


def server_error(request: HttpRequest) -> HttpResponse:
    return render(request, "500.html", status=500)
