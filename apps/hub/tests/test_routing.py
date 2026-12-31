import html
import re
from io import StringIO

import pytest
from django.core.management import call_command

from apps.hub import catalog
from apps.notes.models import Note

pytestmark = pytest.mark.django_db

HUB_PAGES = ["/", "/projects/", "/notes/", "/now/", "/about/"]
# The apps after XrefCodes, in the order every hub page lists them. tetherOps Hybrid is part of
# tetherOps, not an app of its own: no home panel, only a case study inside tetherOps' one.
TOOL_HOSTS = [
    "orvel.ariv24.com",
    "ginkgo.ariv24.com",
    "tetherops.ariv24.com",
    "sudoku.ariv24.com",
    "chess.ariv24.com",
]
# The categories, as (section id, name); the same on home and Projects.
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
    assert 'href="https://chess.ariv24.com"' in content
    assert f'href="{GINKGO}"' in content
    assert "ae24.online" not in content
    assert 'href="https://tetherops.ariv24.com"' in content
    assert "img/xrefcodes-logo.svg" in content
    # Hybrid is part of tetherOps: no row of its own, only a name in the stack table
    assert "hybrid.tetherops.ariv24.com" not in content
    # One row per app, and a filter chip per category, without counts
    assert content.count('<li class="app"') == 6
    for gid, name in GROUPS:
        assert f'data-cat="{gid}" aria-pressed="false">{name}</button>' in content
    assert "chip__n" not in content


def test_home_sections_in_order(client):
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    ids = ["apps", "sql", "look", "puzzle", "stack", "built"]
    positions = [content.index(f'id="{i}"') for i in ids]
    assert positions == sorted(positions)
    # Real screenshots as <picture>: AVIF, WebP, JPEG, and a readable crop on phones
    assert "img/shots/orvel-1440.avif 1440w" in content
    assert (
        'media="(max-width: 600px)" type="image/avif" srcset="/static/img/shots/orvel-phone.avif"'
        in content
    )
    assert 'src="/static/img/shots/orvel-1440.jpg"' in content
    assert 'loading="lazy"' in content
    assert 'class="stack__row"' in content
    assert "<b>PostgreSQL</b>" in content


@pytest.mark.parametrize(
    "path, markers",
    [
        (
            "/",
            ['class="app__link" href="https://xrefcodes.com"']
            + [f'class="app__link" href="https://{h}' for h in TOOL_HOSTS],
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
                'id="chess"',
            ],
        ),
    ],
)
def test_apps_listed_in_order(client, path, markers):
    content = client.get(path, HTTP_HOST="localhost").content.decode()
    positions = [content.index(m) for m in markers]
    assert positions == sorted(positions)


def test_projects_page_has_a_section_per_app(client):
    content = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    for anchor in ["xrefcodes", "orvel", "tetherops", "hybrid", "sudoku", "chess", "ginkgo"]:
        assert f'id="{anchor}"' in content
    assert 'href="https://sudoku.ariv24.com"' in content
    assert "Puzzles are never sent anywhere." in content
    assert 'href="https://chess.ariv24.com"' in content
    assert "Games, positions and pictures are never sent anywhere." in content
    assert "Six working apps" in content
    assert f'href="{GINKGO}"' in content
    assert "Every tool runs on your device." in content
    assert 'href="https://tetherops.ariv24.com"' in content
    assert 'href="https://hybrid.tetherops.ariv24.com"' in content
    # Case studies: problem, decisions, where it stands, what's next
    assert content.count("<h4>The problem</h4>") == 6
    assert content.count("Key decisions</h") == 7  # Hybrid has its own
    assert "About 600 automated tests" in content
    # The category filter, as on home
    assert 'class="chip" type="button" data-cat="fun"' in content
    # Each app's stack, with logos where there are some
    assert '<li class="tech"><svg class="logo"' in content
    assert '<li class="tech tech--plain"><span>PyInstaller</span></li>' in content
    for name in ["Query Lab", "Terminology Mapper", "dbt Orchestrator", "Coming soon"]:
        assert name not in content


def test_header_has_projects_notes_now_about(client):
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    nav = content[content.index('<nav class="nav__links"') : content.index("</nav>")]
    # Apps was folded into Projects on 2026-12-18
    names = [a for a in ["Apps", "Projects", "Notes", "Now", "About"] if f">{a}</a>" in nav]
    assert names == ["Projects", "Notes", "Now", "About"]
    assert "/tools/" not in content
    assert "Contact" not in nav

    content = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    assert '<a href="/projects/" aria-current="page">Projects</a>' in content


def test_layout_switch_on_every_page(client):
    for path in HUB_PAGES:
        content = client.get(path, HTTP_HOST="localhost").content.decode()
        assert '<html lang="en" data-v="a"' in content  # A is the default
        assert 'localStorage.getItem("layout")' in content  # applied before paint
        assert 'data-layout="a"' in content and 'data-layout="b"' in content
        # Fonts are self-hosted: no third-party requests
        assert "fonts.googleapis" not in content and "fonts.gstatic" not in content


@pytest.mark.parametrize("path", ["/projects/"])
def test_category_sections(client, path):
    content = client.get(path, HTTP_HOST="localhost").content.decode()
    for gid, name in GROUPS:
        assert f'id="{gid}"' in content
        assert name in content


@pytest.mark.parametrize("path", ["/tools/", "/apps/"])
def test_old_apps_urls_redirect_to_projects(client, path):
    response = client.get(path, HTTP_HOST="localhost")
    assert response.status_code == 301
    assert response.url == "/projects/"


def test_home_shows_notes_tile(client):
    call_command("import_notes", stdout=StringIO())
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    # The tile lists the newest notes, so check for any published title rather than a fixed one.
    titles = [html.escape(n.title) for n in Note.objects.published()]
    assert any(t in content for t in titles)
    assert 'href="/notes/"' in content


def test_owner_links_hidden_until_set(client, settings):
    settings.SITE_OWNER = {"name": "", "email": "", "github": "", "linkedin": ""}
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert "GitHub" not in content
    assert "mailto:" not in content

    settings.SITE_OWNER = {**settings.SITE_OWNER, "github": "https://github.com/example"}
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert 'href="https://github.com/example"' in content


def test_orvel_is_on_home_and_projects(client):
    for path in ["/", "/projects/"]:
        content = client.get(path, HTTP_HOST="localhost").content.decode()
        assert "https://orvel.ariv24.com" in content
        assert "github.com" not in content.lower()
        assert "Retail Manager" not in content
        assert "ae24.online" not in content
    projects = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    assert 'id="orvel"' in projects
    assert "img/shots/orvel-720.webp 720w" in projects


def test_ginkgo_shows_without_a_tool_count(client):
    # The count changes with every release, so no page states it
    call_command("import_notes", stdout=StringIO())
    for path in ["/", "/projects/", "/notes/", "/notes/inside-ginkgo/"]:
        content = client.get(path, HTTP_HOST="localhost").content.decode()
        assert "Ginkgo" in content
        assert not re.search(r"\b(57|60) (\w+ )?tools", content)
    # The icon's dot that moves through the areas (hub/site.css), wherever Ginkgo shows
    for path in ["/", "/projects/"]:
        content = client.get(path, HTTP_HOST="localhost").content.decode()
        assert '<circle class="gk-pick"' in content


@pytest.mark.parametrize("path", ["/", "/projects/"])
def test_ginkgo_links_open_its_landing_page(client, path):
    content = client.get(path, HTTP_HOST="localhost").content.decode()
    assert f'href="{GINKGO}"' in content
    assert 'href="https://ginkgo.ariv24.com"' not in content


def test_hybrid_is_named_in_full(client):
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert "<span>tetherOps Hybrid</span>" in content
    assert "<span>Hybrid</span>" not in content


def test_sudoku_chart_explains_the_tie(client):
    content = client.get("/", HTTP_HOST="localhost").content.decode()
    assert "tie at 172 because each counts a guess only at a real branch point" in content


def test_closing_bands_speak_to_people_hiring(client):
    home = client.get("/", HTTP_HOST="localhost").content.decode()
    assert '<h2 id="built-h">See how they were built</h2>' in home
    projects = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    assert '<h2 id="contact-h">Want to talk about any of these?</h2>' in projects
    for content in [home, projects]:
        assert "Need a tool like these?" not in content
        assert "for your team?" not in content


def test_projects_link_published_notes_by_site(client):
    call_command("import_notes", stdout=StringIO())
    content = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    xref = content[content.index('id="xrefcodes"') : content.index('id="orvel"')]
    assert 'href="/notes/inside-xrefcodes/"' in xref


def test_now_shows_the_same_next_as_projects(client):
    now = client.get("/now/", HTTP_HOST="localhost").content.decode()
    projects = client.get("/projects/", HTTP_HOST="localhost").content.decode()
    coming = catalog.coming_next()
    assert [a.key for a in coming] == ["xrefcodes", "orvel", "ginkgo", "tetherops", "hybrid"]
    for app in coming:
        assert f'<a href="/projects/#{app.key}">{app.name}</a>' in now
        assert f"<p>{app.next}</p>" in now
        assert f"<p>{app.next}</p>" in projects
    # Nothing planned, so it isn't listed
    assert "/projects/#sudoku" not in now
    assert "/projects/#chess" not in now
    assert f'<time datetime="{catalog.NOW_UPDATED:%Y-%m-%d}">' in now


def test_now_links_the_not_built_note_once_published(client):
    note = Note.objects.create(
        title="Apps I chose not to build",
        slug="apps-i-chose-not-to-build",
        body="Text.",
        status=Note.Status.DRAFT,
    )
    url = "/notes/apps-i-chose-not-to-build/"
    assert url not in client.get("/now/", HTTP_HOST="localhost").content.decode()
    note.status = Note.Status.PUBLISHED
    note.save()
    assert url in client.get("/now/", HTTP_HOST="localhost").content.decode()
