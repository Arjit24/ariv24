from io import StringIO

import pytest
from django.core.management import call_command

pytestmark = pytest.mark.django_db

HUB_PAGES = ["/", "/projects/", "/tools/", "/notes/", "/about/", "/contact/"]
TOOL_HOSTS = [
    "tetherops.ariv24.com",
    "hybrid.tetherops.ariv24.com",
    "orvel.ariv24.com",
    "sudoku.ariv24.com",
    "ginkgo.ariv24.com",
]


@pytest.mark.parametrize("path", HUB_PAGES)
def test_hub_pages_render(client, path):
    response = client.get(path, HTTP_HOST="localhost")
    assert response.status_code == 200
    assert b"Ariv24" in response.content


@pytest.mark.parametrize("host", ["xrefcodes.localhost", "xrefcodes.com", "www.xrefcodes.com"])
def test_xrefcodes_host_serves_xref_urls(client, settings, host):
    settings.ALLOWED_HOSTS = [host]
    response = client.get("/", HTTP_HOST=host)
    assert response.status_code == 200
    assert b"XrefCodes" in response.content
    assert b"Coming soon" in response.content


def test_hub_routes_not_served_on_xref_host(client):
    response = client.get("/about/", HTTP_HOST="xrefcodes.localhost")
    assert response.status_code == 404


def test_host_lookup_ignores_port_and_case(client, settings):
    settings.ALLOWED_HOSTS = ["xrefcodes.com"]
    response = client.get("/", HTTP_HOST="XrefCodes.com:8000")
    assert response.status_code == 200
    assert b"Coming soon" in response.content


def test_home_has_no_upcoming_projects(client):
    response = client.get("/", HTTP_HOST="localhost")
    content = response.content.decode()
    for name in ["Query Lab", "Terminology Mapper", "dbt Orchestrator", "Coming soon"]:
        assert name not in content


def test_home_links_to_projects_page(client):
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert 'href="/projects/"' in content
    assert 'href="https://xrefcodes.com"' in content
    assert 'href="https://orvel.ariv24.com"' in content
    assert 'href="https://sudoku.ariv24.com"' in content
    assert 'href="https://ginkgo.ariv24.com"' in content
    assert "ae24.online" not in content
    assert 'href="https://tetherops.ariv24.com"' in content
    assert "img/xrefcodes-logo.svg" in content
    assert 'href="https://hybrid.tetherops.ariv24.com"' in content
    # Home is a peek: each tool links to its write-up, and the live demos live on the projects page.
    for anchor in ["xrefcodes", "tetherops", "hybrid", "orvel", "ginkgo"]:
        assert f'href="/projects/#{anchor}"' in content
    assert "data-replay" not in content


@pytest.mark.parametrize(
    "path, markers",
    [
        (
            "/",
            [
                'id="xref-title"',
                'id="tether-title"',
                'id="hybrid-title"',
                'id="orvel-title"',
                'id="sudoku-title"',
                'id="ginkgo-title"',
            ],
        ),
        (
            "/projects/",
            ['id="tetherops"', 'id="hybrid"', 'id="orvel"', 'id="sudoku"', 'id="ginkgo"'],
        ),
        ("/tools/", [f'<h3><a class="cover" href="https://{h}' for h in TOOL_HOSTS]),
    ],
)
def test_apps_listed_in_order(client, path, markers):
    content = client.get(path, HTTP_HOST="localhost").content.decode()
    positions = [content.index(m) for m in markers]
    assert positions == sorted(positions)


def test_projects_page_has_a_section_per_app(client):
    content = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    for anchor in ["xrefcodes", "orvel", "tetherops", "hybrid", "sudoku", "ginkgo"]:
        assert f'id="{anchor}"' in content
    assert "data-replay-btn" in content
    assert 'href="https://sudoku.ariv24.com"' in content
    assert "Puzzles are never sent anywhere." in content
    assert 'href="https://ginkgo.ariv24.com"' in content
    assert "Every tool runs on your device." in content
    assert 'href="https://tetherops.ariv24.com"' in content
    for name in ["Query Lab", "Terminology Mapper", "dbt Orchestrator", "Coming soon"]:
        assert name not in content


def test_header_has_projects_tools_notes_about(client):
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    nav = content[content.index('<nav class="nav"') : content.index("</nav>")]
    assert '<a href="/projects/" class="keep">Projects</a>' in nav
    assert '<a href="/tools/" class="keep">Tools</a>' in nav
    assert '<a href="/notes/">Notes</a>' in nav
    assert '<a href="/about/">About</a>' in nav
    assert "Contact" not in nav

    content = client.get("/tools/", HTTP_HOST="localhost").content.decode()
    assert '<a href="/tools/" class="keep" aria-current="page">Tools</a>' in content
    for name in ["XrefCodes", "Orvel", "tetherOps"]:
        assert name in content
    assert 'href="https://hybrid.tetherops.ariv24.com">tetherOps Hybrid</a>' in content
    assert 'href="https://orvel.ariv24.com">Orvel</a>' in content
    assert 'href="https://sudoku.ariv24.com">Sudoku Solver</a>' in content
    assert 'href="https://ginkgo.ariv24.com">Ginkgo</a>' in content
    assert "6 tools" in content


def test_old_apps_url_redirects_to_tools(client):
    response = client.get("/apps/", HTTP_HOST="localhost")
    assert response.status_code == 301
    assert response.url == "/tools/"


def test_home_shows_notes_tile(client):
    call_command("import_notes", stdout=StringIO())
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert "Inside XrefCodes" in content
    assert 'href="/notes/"' in content


def test_owner_links_hidden_until_set(client, settings):
    settings.SITE_OWNER = {"name": "", "email": "", "github": "", "linkedin": ""}
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert "GitHub" not in content
    assert "mailto:" not in content

    settings.SITE_OWNER = {**settings.SITE_OWNER, "github": "https://github.com/example"}
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert 'href="https://github.com/example"' in content


def test_orvel_is_on_home_projects_and_tools(client):
    for path in ["/", "/projects/", "/tools/"]:
        content = client.get(path, HTTP_HOST="localhost").content.decode()
        assert "https://orvel.ariv24.com" in content
        assert "github.com" not in content.lower()
        assert "Retail Manager" not in content
        assert "ae24.online" not in content
    projects = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    assert 'id="orvel"' in projects
    assert "img/orvel/dashboard" in projects
