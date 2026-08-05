from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect
from django.urls import reverse

from .forms import ContactForm
from .models import Skill, Project, Certificate, TimelineEvent, Program, Statistic, SkillCategory

CATEGORY_ICONS = {
    SkillCategory.LANGUAGE: 'terminal',
    SkillCategory.BACKEND: 'layers',
    SkillCategory.DATABASE: 'database',
    SkillCategory.ENGINEERING: 'target',
    SkillCategory.AI: 'cpu',
    SkillCategory.TOOL: 'wrench',
}


def home(request):
    """Single-page portfolio: hero, about, skills, projects, timeline,
    certificates, stats and contact — all in one SEO-friendly document.
    """
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save()
            # Best-effort email notification; never blocks the user's request.
            try:
                send_mail(
                    subject=f'[Portfolio] New message from {contact_message.name}',
                    message=(
                        f'Name: {contact_message.name}\n'
                        f'Email: {contact_message.email}\n'
                        f'Subject: {contact_message.subject}\n\n'
                        f'{contact_message.message}'
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.CONTACT_EMAIL],
                    fail_silently=True,
                )
            except Exception:
                pass
            messages.success(request, "Thanks! Your message was sent — I'll reply soon.")
            return redirect(f"{reverse('portfolio:home')}#contact")
    else:
        form = ContactForm()

    skills = Skill.objects.all()
    groups = {}
    for skill in skills:
        groups.setdefault(skill.category, {
            'label': skill.get_category_display(),
            'icon': CATEGORY_ICONS.get(skill.category, 'code'),
            'skills': [],
        })['skills'].append(skill)
    # Preserve the declared category order from SkillCategory.choices.
    skill_groups = [groups[key] for key, _ in SkillCategory.choices if key in groups]

    context = {
        'form': form,
        'skill_groups': skill_groups,
        'projects': Project.objects.filter(is_featured=True),
        'certificates': Certificate.objects.all(),
        'timeline_events': TimelineEvent.objects.all(),
        'programs': Program.objects.all(),
        'statistics': Statistic.objects.all(),
        # Page-specific SEO overrides (falls back to context_processor defaults if omitted).
        'meta_title': 'Diano C. Budimbo Já — Backend Developer, Software Engineer & AI',
        'meta_description': (
            'Computer Science student and backend developer from Luanda, Angola. '
            'Building scalable backend systems with Python, Django and Flask, and '
            'applying Artificial Intelligence to real-world problems in agriculture, '
            'health and finance.'
        ),
    }
    return render(request, 'portfolio/home.html', context)
