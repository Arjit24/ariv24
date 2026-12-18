"""Link previews: Open Graph tags with an absolute image on hub pages and notes; the touch icon."""

import html
import re

import pytest
from django.utils import timezone

from apps.notes.models import Note

pytestmark = pytest.mark.django_db


def meta(body, prop):
    match = re.search(rf'<meta (?:property|name)="{re.escape(prop)}" content="([^"]*)"', body)
    assert match, f"{prop} missing"
    return html.unescape(match.group(1))


def tag(body, name):
    return html.unescape(re.search(rf"<{name}>(.*?)</{name}>", body, re.S).group(1)).strip()


@pytest.mark.parametrize(
    "url", ["/", "/tools/", "/projects/", "/notes/", "/about/", "/no-such-page/"]
)
def test_hub_pages_have_link_previews(client, url):
    body = client.get(url, HTTP_HOST="localhost").content.decode()
    assert meta(body, "og:title") == tag(body, "title")
    assert meta(body, "og:description") == meta(body, "description")
    assert meta(body, "og:image").startswith("http://localhost/")
    assert meta(body, "og:image").endswith(".png")
    assert meta(body, "og:image:width") == "1200"
    assert meta(body, "og:image:height") == "630"
    assert meta(body, "og:image:alt")
    assert meta(body, "twitter:card") == "summary_large_image"
    assert body.count('property="og:title"') == 1
    assert 'rel="apple-touch-icon"' in body


def test_note_keeps_its_own_title_and_gets_the_image(client):
    note = Note.objects.create(
        title="A note",
        slug="a-note",
        summary="What it says.",
        status=Note.Status.PUBLISHED,
        published_at=timezone.now(),
    )
    body = client.get(note.get_absolute_url(), HTTP_HOST="localhost").content.decode()
    assert body.count('property="og:title"') == 1
    assert meta(body, "og:title") == "A note"
    assert meta(body, "og:description") == "What it says."
    assert meta(body, "og:image").startswith("http://localhost/")
    assert meta(body, "twitter:card") == "summary_large_image"


def test_apple_touch_icon_serves_a_png(client):
    response = client.get("/apple-touch-icon.png", HTTP_HOST="localhost")
    assert response.status_code == 200
    assert response["Content-Type"] == "image/png"
    assert b"".join(response.streaming_content).startswith(b"\x89PNG")
