import json
import urllib.error

import pytest
from django.core.mail import EmailMessage

from apps.hub.mail import WorkerEmailBackend


@pytest.fixture
def worker(settings, monkeypatch):
    settings.CONTACT_WORKER_URL = "https://contact.example.workers.dev"
    settings.CONTACT_WORKER_SECRET = "s3cret"
    calls = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def urlopen(request, timeout):
        calls.append(request)
        return Response()

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    return calls


def message():
    return EmailMessage(
        subject="Ariv24 contact: Ada",
        body="Hello there.",
        to=["ignored@example.com"],
        reply_to=["ada@example.com"],
    )


def test_posts_subject_text_and_reply_to(worker):
    assert WorkerEmailBackend().send_messages([message()]) == 1
    (request,) = worker
    assert request.full_url == "https://contact.example.workers.dev"
    assert request.get_header("Authorization") == "Bearer s3cret"
    assert json.loads(request.data) == {
        "subject": "Ariv24 contact: Ada",
        "text": "Hello there.",
        "reply_to": "ada@example.com",
    }


def test_rejection_raises(worker, monkeypatch):
    def refuse(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 401, "Unauthorized", {}, None)

    monkeypatch.setattr("urllib.request.urlopen", refuse)
    with pytest.raises(urllib.error.HTTPError):
        WorkerEmailBackend().send_messages([message()])
    assert WorkerEmailBackend(fail_silently=True).send_messages([message()]) == 0


def test_contact_form_uses_worker(client, settings, worker):
    settings.EMAIL_BACKEND = "apps.hub.mail.WorkerEmailBackend"
    settings.CONTACT_FORM_ENABLED = True
    data = {
        "name": "Ada",
        "email": "ada@example.com",
        "message": "Hi from the form.",
        "website": "",
    }
    response = client.post("/contact/", data, HTTP_HOST="localhost")
    assert response.status_code == 302
    assert json.loads(worker[0].data)["reply_to"] == "ada@example.com"
