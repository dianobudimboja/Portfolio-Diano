import time

import pytest
from django.core import mail, signing

from portfolio.forms import _SALT
from portfolio.models import ContactMessage

pytestmark = pytest.mark.django_db


def issued(seconds_ago: float = 10) -> str:
    return signing.dumps(time.time() - seconds_ago, salt=_SALT)


def payload(**overrides):
    data = {
        "name": "Recrutadora",
        "email": "rh@empresa.co.ao",
        "subject": "Vaga Full Stack",
        "message": "Gostaríamos de falar sobre uma vaga.",
        "website": "",
        "issued": issued(),
    }
    data.update(overrides)
    return data


@pytest.fixture(autouse=True)
def _clear_cache():
    from django.core.cache import cache

    cache.clear()


def test_valid_message_is_saved_and_notified(client, content, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    response = client.post("/", payload())
    assert response.status_code == 302
    assert response["Location"].endswith("#contacto")
    message = ContactMessage.objects.get()
    assert message.language == "pt"
    assert len(mail.outbox) == 1


def test_english_message_records_language(client, content):
    client.post("/en/", payload())
    assert ContactMessage.objects.get().language == "en"


def test_honeypot_blocks_bots(client, content):
    response = client.post("/", payload(website="http://spam.example"))
    assert response.status_code == 400
    assert not ContactMessage.objects.exists()


def test_too_fast_submission_is_rejected(client, content):
    response = client.post("/", payload(issued=issued(seconds_ago=0)))
    assert response.status_code == 400
    assert not ContactMessage.objects.exists()


def test_tampered_timestamp_is_rejected(client, content):
    response = client.post("/", payload(issued="forged"))
    assert response.status_code == 400


def test_invalid_email_shows_field_error(client, content):
    response = client.post("/", payload(email="not-an-email"))
    assert response.status_code == 400
    assert "field--error" in response.content.decode()


def test_rate_limit(client, content, settings):
    settings.CONTACT_RATE_LIMIT = 2
    for _ in range(2):
        assert client.post("/", payload()).status_code == 302
    response = client.post("/", payload())
    assert response.status_code == 400
    assert ContactMessage.objects.count() == 2


def test_email_failure_does_not_lose_message(client, content, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    settings.EMAIL_HOST = "127.0.0.1"
    settings.EMAIL_PORT = 1
    assert client.post("/", payload()).status_code == 302
    assert ContactMessage.objects.count() == 1
