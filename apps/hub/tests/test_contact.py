import pytest
from django.core import mail
from django.core.cache import cache

# About looks up the note it links to
pytestmark = pytest.mark.django_db

VALID = {
    "name": "Ada Lovelace",
    "email": "ada@example.com",
    "message": "Hello there.",
    "website": "",
}


@pytest.fixture(autouse=True)
def contact_settings(settings):
    settings.CONTACT_FORM_ENABLED = True
    settings.CONTACT_TO_EMAIL = "owner@example.com"
    cache.clear()


def post(client, **data):
    return client.post("/about/", {**VALID, **data}, HTTP_HOST="localhost")


def test_form_shown_when_enabled(client):
    content = client.get("/about/", HTTP_HOST="localhost").content.decode()
    assert 'name="message"' in content
    assert 'id="contact"' in content
    assert "contact@ariv24.com" in content


def test_form_hidden_without_mail_server(client, settings):
    settings.CONTACT_FORM_ENABLED = False
    content = client.get("/about/", HTTP_HOST="localhost").content.decode()
    assert 'name="message"' not in content
    assert post(client).status_code == 302
    assert len(mail.outbox) == 0


def test_message_is_emailed_to_owner(client):
    response = post(client, name="Ada\nLovelace")
    assert response.status_code == 302
    assert response.url == "/about/?sent#contact"
    (sent,) = mail.outbox
    assert sent.to == ["owner@example.com"]
    assert sent.reply_to == ["ada@example.com"]
    assert sent.subject == "Ariv24 contact: Ada Lovelace"
    assert "Hello there." in sent.body


def test_thanks_shown_after_sending(client):
    content = client.get("/about/?sent", HTTP_HOST="localhost").content.decode()
    assert "your message is on its way" in content


def test_invalid_email_is_rejected(client):
    response = post(client, email="not-an-email")
    assert response.status_code == 200
    assert 'aria-invalid="true"' in response.content.decode()
    assert len(mail.outbox) == 0


def test_honeypot_sends_nothing(client):
    assert post(client, website="spam.example").status_code == 302
    assert len(mail.outbox) == 0


def test_rate_limited_per_ip(client):
    for _ in range(5):
        assert post(client).status_code == 302
    response = post(client)
    assert response.status_code == 200
    assert len(mail.outbox) == 5


def test_send_failure_is_reported(client, monkeypatch):
    def fail(*args, **kwargs):
        raise OSError("smtp down")

    monkeypatch.setattr("django.core.mail.EmailMessage.send", fail)
    response = post(client)
    assert response.status_code == 200
    assert "couldn’t be sent" in response.content.decode()


def test_contact_page_redirects_to_about(client):
    response = client.get("/contact/", HTTP_HOST="localhost")
    assert response.status_code == 301
    assert response.url == "/about/#contact"


@pytest.mark.django_db
def test_contact_links_point_to_about(client):
    projects = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    assert 'href="/about/#contact"' in projects
    for path in ["/", "/projects/"]:
        content = client.get(path, HTTP_HOST="localhost").content.decode()
        assert 'href="/contact/"' not in content
