import time

from django import forms
from django.conf import settings
from django.core import signing
from django.utils.translation import gettext_lazy as _

from .models import ContactMessage

_SALT = "portfolio.contact.issued"


class ContactForm(forms.ModelForm):
    """Contact form with two silent anti-spam checks.

    * ``website`` is a honeypot: hidden from people, filled in by bots.
    * ``issued`` is a signed timestamp: a submission sent sooner than
      ``CONTACT_MIN_SECONDS`` after the page rendered is treated as automated,
      and a tampered value is rejected.
    """

    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))
    issued = forms.CharField(widget=forms.HiddenInput)

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "subject": forms.TextInput(),
            "message": forms.Textarea(attrs={"rows": 6}),
        }
        labels = {
            "name": _("Nome"),
            "email": _("Email"),
            "subject": _("Assunto (opcional)"),
            "message": _("Mensagem"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            self.initial["issued"] = signing.dumps(time.time(), salt=_SALT)

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError(_("Não foi possível enviar a mensagem."))
        return ""

    def clean_issued(self):
        try:
            issued = signing.loads(self.cleaned_data["issued"], salt=_SALT, max_age=60 * 60 * 24)
        except signing.BadSignature as exc:
            raise forms.ValidationError(_("O formulário expirou. Recarregue a página e tente de novo.")) from exc
        if time.time() - float(issued) < settings.CONTACT_MIN_SECONDS:
            raise forms.ValidationError(_("Não foi possível enviar a mensagem."))
        return issued

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError(_("Escreva pelo menos 10 caracteres."))
        return message
