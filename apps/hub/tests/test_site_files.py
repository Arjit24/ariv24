"""What every site is asked for: robots.txt, favicon.ico, error pages and canonical links."""

import pytest
from django.template.loader import render_to_string

pytestmark = pytest.mark.django_db


def test_robots_txt_points_at_the_sitemap(client):
    response = client.get("/robots.txt", HTTP_HOST="localhost")
    assert response.status_code == 200
    assert response["Content-Type"] == "text/plain"
    body = response.content.decode()
    assert "User-agent: *" in body
    assert "Disallow: /admin/" in body
    assert "Sitemap: http://localhost/sitemap.xml" in body


def test_favicon_ico_redirects_to_the_icon(client):
    response = client.get("/favicon.ico", HTTP_HOST="localhost")
    assert response.status_code == 302
    assert response.url.endswith("img/favicon.svg")


def test_hub_404_is_a_real_page(client):
    response = client.get("/nope/", HTTP_HOST="localhost")
    assert response.status_code == 404
    content = response.content.decode()
    assert "Page not found" in content
    assert 'href="/notes/"' in content
    assert 'content="noindex"' in content
    assert 'rel="canonical"' not in content


def test_xref_404_does_not_link_to_hub_pages(client):
    response = client.get("/about/", HTTP_HOST="xrefcodes.localhost")
    assert response.status_code == 404
    content = response.content.decode()
    assert "Page not found" in content
    assert "XrefCodes" in content
    assert "/projects/" not in content


def test_500_page_renders_without_a_request():
    content = render_to_string("500.html")
    assert "Something went wrong" in content
    assert 'href="/"' in content


def test_canonical_and_og_url_drop_the_query_string(client):
    content = client.get("/contact/?sent", HTTP_HOST="localhost").content.decode()
    assert '<link rel="canonical" href="http://localhost/contact/">' in content
    assert '<meta property="og:url" content="http://localhost/contact/">' in content
