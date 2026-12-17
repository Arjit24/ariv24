from io import StringIO

import pytest
from django.core.management import call_command

pytestmark = pytest.mark.django_db

HUB_PAGES = ["/", "/projects/", "/tools/", "/notes/", "/about/"]
# The apps after XrefCodes, in the order every hub page lists them. tetherOps Hybrid is part of
# tetherOps, not an app of its own: no home chip or Apps row, only a link from tetherOps and its
# own write-up on the projects page.
TOOL_HOSTS = [
    "orvel.ariv24.com",
    "ginkgo.ariv24.com",
    "tetherops.ariv24.com",
    "sudoku.ariv24.com",
]
# The categories, as (section id, name); the same on home, Apps and Projects.
GROUPS = [("business", "Business"), ("data-tools", "Data tools"), ("fun", "Fun")]
# Ginkgo opens its workspace, not its landing page, for anyone who has used a tool there, unless
# the address names the landing page (#/), so the hub always links to that.
GINKGO = "https://ginkgo.ariv24.com/#/"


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
    assert f'href="{GINKGO}"' in content
    assert "ae24.online" not in content
    assert 'href="https://tetherops.ariv24.com"' in content
    assert "img/xrefcodes-logo.svg" in content
    # Home is a peek: each category leads to its write-ups, and the demos live on the projects page.
    for gid, _ in GROUPS:
        assert f'href="/projects/#{gid}"' in content
    assert "data-replay" not in content
    # Hybrid is part of tetherOps: no chip of its own
    assert "hybrid.tetherops.ariv24.com" not in content
    # The home page names every app and counts none
    assert content.count('class="chip"') == 5


@pytest.mark.parametrize(
    "path, markers",
    [
        (
            "/",
            ['href="/projects/#business">Business', 'class="chip" href="https://xrefcodes.com"']
            + [f'class="chip" href="https://{TOOL_HOSTS[0]}']
            + ['href="/projects/#data-tools">Data tools']
            + [f'class="chip" href="https://{h}' for h in TOOL_HOSTS[1:3]]
            + ['href="/projects/#fun">Fun', f'class="chip" href="https://{TOOL_HOSTS[3]}'],
        ),
        (
            "/projects/",
            [
                'id="business"',
                'id="xrefcodes"',
                'id="orvel"',
                'id="data-tools"',
                'id="ginkgo"',
                'id="tetherops"',
                'id="hybrid"',
                'id="fun"',
                'id="sudoku"',
            ],
        ),
        (
            "/tools/",
            ['id="business"', '<h3><a class="cover" href="https://xrefcodes.com"']
            + [f'<h3><a class="cover" href="https://{TOOL_HOSTS[0]}', 'id="data-tools"']
            + [f'<h3><a class="cover" href="https://{h}' for h in TOOL_HOSTS[1:3]]
            + ['id="fun"', f'<h3><a class="cover" href="https://{TOOL_HOSTS[3]}'],
        ),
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
    assert f'href="{GINKGO}"' in content
    assert "Every tool runs on your device." in content
    assert 'href="https://tetherops.ariv24.com"' in content
    for name in ["Query Lab", "Terminology Mapper", "dbt Orchestrator", "Coming soon"]:
        assert name not in content


def test_header_has_apps_projects_notes_about(client):
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    nav = content[content.index('<nav class="nav"') : content.index("</nav>")]
    # The page lives at /tools/ but is called Apps: Ginkgo alone has 57 tools. Apps come first,
    # as on the home page: the apps, then their write-ups.
    apps = '<a href="/tools/" class="keep">Apps</a>'
    projects = '<a href="/projects/" class="keep">Projects</a>'
    assert nav.index(apps) < nav.index(projects)
    assert '<a href="/notes/">Notes</a>' in nav
    assert '<a href="/about/">About</a>' in nav
    assert "Contact" not in nav

    content = client.get("/tools/", HTTP_HOST="localhost").content.decode()
    assert '<a href="/tools/" class="keep" aria-current="page">Apps</a>' in content
    assert "<title>Apps · Ariv24</title>" in content
    for name in ["XrefCodes", "Orvel", "tetherOps"]:
        assert name in content
    assert 'href="https://hybrid.tetherops.ariv24.com">Hybrid desktop app</a>' in content
    assert "tetherOps Hybrid" not in content
    assert 'href="https://orvel.ariv24.com">Orvel</a>' in content
    assert 'href="https://sudoku.ariv24.com">Sudoku Solver</a>' in content
    assert f'href="{GINKGO}">Ginkgo</a>' in content
    assert "5 apps" not in content
    assert content.count('<li class="app-row">') == 5


@pytest.mark.parametrize("path", ["/tools/", "/projects/"])
def test_category_menu_jumps_to_each_section(client, path):
    content = client.get(path, HTTP_HOST="localhost").content.decode()
    menu = content[content.index('<nav class="cat-nav"') :]
    menu = menu[: menu.index("</nav>")]
    for gid, name in GROUPS:
        assert f'<a href="#{gid}">{name}</a>' in menu
        assert f'id="{gid}"' in content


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


def test_ginkgo_shows_as_a_suite(client):
    tools = client.get("/tools/", HTTP_HOST="localhost").content.decode()
    assert 'aria-label="Tools by area"' in tools
    assert "Web app, CLI, MCP" in tools
    projects = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    assert "57 tools in 9 areas" in projects
    grid = projects[projects.index('class="areas-grid"') : projects.index('class="ways-in"')]
    assert grid.count("<li") == 9
    # The icon's dot that moves through the areas (hub/base.css), wherever Ginkgo shows
    for path in ["/", "/tools/", "/projects/"]:
        content = client.get(path, HTTP_HOST="localhost").content.decode()
        assert '<circle class="gk-pick"' in content


@pytest.mark.parametrize("path", ["/", "/tools/", "/projects/"])
def test_ginkgo_links_open_its_landing_page(client, path):
    content = client.get(path, HTTP_HOST="localhost").content.decode()
    assert f'href="{GINKGO}"' in content
    assert 'href="https://ginkgo.ariv24.com"' not in content
