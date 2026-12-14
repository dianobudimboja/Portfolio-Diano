import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from portfolio.admin import MAX_CV_BYTES, CVDocumentAdminForm, PortraitPhotoAdminForm
from portfolio.models import CVDocument, PortraitPhoto, Project

pytestmark = pytest.mark.django_db

SAMPLE_PDF = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"
SAMPLE_PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
SAMPLE_JPG = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00"
SAMPLE_WEBP = b"RIFF\x24\x00\x00\x00WEBPVP8 "


@pytest.fixture
def superuser():
    User = get_user_model()
    return User.objects.create_superuser(username="admin", email="admin@example.com", password="strong-password-123")


def test_admin_allows_editing_projects_and_other_content(client, superuser, content):
    client.force_login(superuser)
    solvo = Project.objects.get(slug="solvo")

    changelist = client.get(reverse("admin:portfolio_project_changelist"))
    assert changelist.status_code == 200
    assert "Adicionar project" in changelist.content.decode()

    change_url = reverse("admin:portfolio_project_change", args=[solvo.pk])
    change_page = client.get(change_url)
    assert change_page.status_code == 200
    assert 'name="status"' in change_page.content.decode()
    assert 'name="live_url"' in change_page.content.decode()

    for model_name in ("experience", "skillgroup", "recognition", "cvdocument", "portraitphoto"):
        add_page = client.get(reverse(f"admin:portfolio_{model_name}_add"))
        assert add_page.status_code == 200


def test_admin_can_update_project_status_and_live_url(client, superuser, content):
    client.force_login(superuser)
    solvo = Project.objects.get(slug="solvo")
    response = client.post(
        reverse("admin:portfolio_project_changelist"),
        {
            "form-TOTAL_FORMS": "1",
            "form-INITIAL_FORMS": "1",
            "form-MIN_NUM_FORMS": "0",
            "form-MAX_NUM_FORMS": "1000",
            "form-0-id": str(solvo.pk),
            "form-0-status": Project.Status.PRODUCTION,
            "form-0-featured": "on",
            "form-0-order": str(solvo.order),
            "_save": "Guardar",
        },
    )
    assert response.status_code == 302
    solvo.refresh_from_db()
    assert solvo.status == Project.Status.PRODUCTION


def test_cv_admin_upload_and_validation(client, superuser):
    client.force_login(superuser)
    upload = SimpleUploadedFile("Novo_CV_2027.pdf", SAMPLE_PDF, content_type="application/pdf")
    response = client.post(
        reverse("admin:portfolio_cvdocument_add"),
        {"language": "pt", "pdf_file": upload, "filename": ""},
    )
    assert response.status_code == 302
    cv = CVDocument.objects.get(language="pt")
    assert cv.filename == "Novo_CV_2027.pdf"
    assert bytes(cv.data) == SAMPLE_PDF
    assert cv.file_size == len(SAMPLE_PDF)

    # Editing metadata without re-uploading preserves the existing PDF bytes.
    form = CVDocumentAdminForm(data={"language": "pt", "filename": "Diano_CV_PT.pdf"}, instance=cv)
    assert form.is_valid(), form.errors
    updated = form.save()
    assert updated.filename == "Diano_CV_PT.pdf"
    assert bytes(updated.data) == SAMPLE_PDF


def test_cv_admin_rejects_non_pdf_and_oversized_files():
    bad_file = SimpleUploadedFile("notes.txt", b"not a pdf", content_type="text/plain")
    form = CVDocumentAdminForm(data={"language": "pt"}, files={"pdf_file": bad_file})
    assert not form.is_valid()
    assert "pdf_file" in form.errors

    too_big = SimpleUploadedFile("huge.pdf", b"%PDF-" + b"0" * MAX_CV_BYTES, content_type="application/pdf")
    form_big = CVDocumentAdminForm(data={"language": "pt"}, files={"pdf_file": too_big})
    assert not form_big.is_valid()
    assert "pdf_file" in form_big.errors

    missing = CVDocumentAdminForm(data={"language": "pt"})
    assert not missing.is_valid()
    assert "pdf_file" in missing.errors


def test_cv_download_uses_uploaded_pdf_and_falls_back_to_static(client, content):
    # Without DB override -> falls back to static PDF.
    fallback = client.get("/cv/pt/")
    assert fallback.status_code == 302
    assert fallback["Location"].endswith("/static/portfolio/files/Diano_Budimbo_Ja_CV_PT.pdf")

    # With DB override -> serves uploaded PDF directly.
    CVDocument.objects.create(
        language="pt",
        filename="Diano_CV_Atualizado.pdf",
        file_size=len(SAMPLE_PDF),
        data=SAMPLE_PDF,
    )
    uploaded = client.get("/cv/pt/")
    assert uploaded.status_code == 200
    assert uploaded["Content-Type"] == "application/pdf"
    assert uploaded["Content-Disposition"] == 'attachment; filename="Diano_CV_Atualizado.pdf"'
    assert uploaded.content == SAMPLE_PDF

    # English still falls back to static until an EN CV is uploaded.
    en_fallback = client.get("/cv/en/")
    assert en_fallback.status_code == 302
    assert en_fallback["Location"].endswith("/static/portfolio/files/Diano_Budimbo_Ja_CV_EN.pdf")

    # Unknown language -> 404.
    assert client.get("/cv/fr/").status_code == 404


def test_pages_link_to_dynamic_cv_url(client, content):
    pt_html = client.get("/").content.decode()
    assert 'href="/cv/pt/"' in pt_html
    en_html = client.get("/en/").content.decode()
    assert 'href="/cv/en/"' in en_html


def test_portrait_admin_upload_and_single_active(client, superuser):
    client.force_login(superuser)
    upload_1 = SimpleUploadedFile("diano-nova.jpg", SAMPLE_JPG, content_type="image/jpeg")
    resp_1 = client.post(
        reverse("admin:portfolio_portraitphoto_add"),
        {"label": "Foto 1", "is_active": "on", "image_file": upload_1, "filename": ""},
    )
    assert resp_1.status_code == 302
    first = PortraitPhoto.objects.get(label="Foto 1")
    assert first.content_type == "image/jpeg"
    assert first.is_active is True

    upload_2 = SimpleUploadedFile("diano-png.png", SAMPLE_PNG, content_type="image/png")
    resp_2 = client.post(
        reverse("admin:portfolio_portraitphoto_add"),
        {"label": "Foto 2", "is_active": "on", "image_file": upload_2, "filename": ""},
    )
    assert resp_2.status_code == 302
    first.refresh_from_db()
    second = PortraitPhoto.objects.get(label="Foto 2")
    assert first.is_active is False
    assert second.is_active is True
    assert second.content_type == "image/png"


def test_portrait_admin_validation_and_webp():
    bad = SimpleUploadedFile("doc.pdf", SAMPLE_PDF, content_type="application/pdf")
    form_bad = PortraitPhotoAdminForm(data={"label": "X", "is_active": True}, files={"image_file": bad})
    assert not form_bad.is_valid()
    assert "image_file" in form_bad.errors

    too_big = SimpleUploadedFile("big.jpg", SAMPLE_JPG + b"0" * MAX_CV_BYTES, content_type="image/jpeg")
    form_big = PortraitPhotoAdminForm(data={"label": "X", "is_active": True}, files={"image_file": too_big})
    assert not form_big.is_valid()
    assert "image_file" in form_big.errors

    webp = SimpleUploadedFile("avatar.webp", SAMPLE_WEBP, content_type="image/webp")
    form_ok = PortraitPhotoAdminForm(data={"label": "WebP", "is_active": True}, files={"image_file": webp})
    assert form_ok.is_valid(), form_ok.errors
    saved = form_ok.save()
    assert saved.content_type == "image/webp"


def test_portrait_endpoint_and_home_rendering(client, content):
    # Default: falls back to static photo and <picture> sources on home page.
    fallback = client.get("/foto/")
    assert fallback.status_code == 302
    assert fallback["Location"].endswith("/static/portfolio/img/diano-800.jpg")
    default_home = client.get("/").content.decode()
    assert "diano-480.webp" in default_home

    # Active custom portrait: /foto/ serves it and home page switches away from static webp <source>.
    PortraitPhoto.objects.create(
        label="Nova foto",
        is_active=True,
        filename="nova.png",
        content_type="image/png",
        file_size=len(SAMPLE_PNG),
        data=SAMPLE_PNG,
    )
    served = client.get("/foto/")
    assert served.status_code == 200
    assert served["Content-Type"] == "image/png"
    assert served.content == SAMPLE_PNG

    custom_home = client.get("/").content.decode()
    assert "/foto/?v=" in custom_home
    assert "diano-480.webp" not in custom_home


def test_project_live_button_label_auto_and_custom(client, content):
    solvo = Project.objects.get(slug="solvo")
    solvo.live_url = "https://play.google.com/store/apps/details?id=com.solvo"
    solvo.save()

    pt_html = client.get("/projectos/solvo/").content.decode()
    assert "Abrir na Play Store" in pt_html
    en_html = client.get("/en/projects/solvo/").content.decode()
    assert "Open on Play Store" in en_html

    # Custom labels override automatic store detection.
    solvo.live_label_pt = "Descarregar app Solvo"
    solvo.live_label_en = "Get Solvo app"
    solvo.save()

    pt_custom = client.get("/projectos/solvo/").content.decode()
    assert "Descarregar app Solvo" in pt_custom
    en_custom = client.get("/en/projects/solvo/").content.decode()
    assert "Get Solvo app" in en_custom

    # Regular web URLs still default to "Abrir o site" / "Visit the site".
    cientificando_pt = client.get("/projectos/cientificando/").content.decode()
    assert "Abrir o site" in cientificando_pt
    cientificando_en = client.get("/en/projects/cientificando/").content.decode()
    assert "Visit the site" in cientificando_en
