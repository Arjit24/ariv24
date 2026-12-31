from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import CommandError, call_command
from django.utils import timezone

from apps.hub import catalog
from apps.notes.models import Note, Tag

pytestmark = pytest.mark.django_db

NOTE_FILE = """---
title: A note
summary: What it is about.
site: XrefCodes
tags: dbt, Healthcare data
status: published
published: 2026-11-01
---
Intro paragraph.

## First section

<figure class="diagram"><svg viewBox="0 0 10 10"><rect class="box"/></svg></figure>
"""


def import_notes(*args):
    out = StringIO()
    call_command("import_notes", *args, stdout=out)
    return out.getvalue()


def make(title, status=Note.Status.PUBLISHED, **kwargs):
    return Note.objects.create(
        title=title, slug=title.lower().replace(" ", "-"), summary="s", status=status, **kwargs
    )


# import_notes


def test_import_creates_then_skips_unchanged(tmp_path):
    (tmp_path / "a-note.md").write_text(NOTE_FILE)
    assert "created a-note" in import_notes(str(tmp_path))

    note = Note.objects.get(slug="a-note")
    assert note.title == "A note"
    assert note.site == "XrefCodes"
    assert note.is_live
    assert note.published_at.date().isoformat() == "2026-11-01"
    assert sorted(note.tags.values_list("slug", flat=True)) == ["dbt", "healthcare-data"]
    assert note.body.startswith("Intro paragraph.")

    assert "unchanged a-note" in import_notes(str(tmp_path))


def test_admin_edits_survive_until_the_file_changes(tmp_path):
    path = tmp_path / "a-note.md"
    path.write_text(NOTE_FILE)
    import_notes(str(tmp_path))
    Note.objects.filter(slug="a-note").update(title="Fixed in admin")

    import_notes(str(tmp_path))
    assert Note.objects.get(slug="a-note").title == "Fixed in admin"

    path.write_text(NOTE_FILE.replace("title: A note", "title: A new title"))
    assert "updated a-note" in import_notes(str(tmp_path))
    assert Note.objects.get(slug="a-note").title == "A new title"


def test_force_and_dry_run(tmp_path):
    (tmp_path / "a-note.md").write_text(NOTE_FILE)
    assert "created a-note" in import_notes(str(tmp_path), "--dry-run")
    assert not Note.objects.exists()

    import_notes(str(tmp_path))
    assert "updated a-note" in import_notes(str(tmp_path), "--force")


def test_prune_deletes_notes_whose_file_is_gone(tmp_path, settings):
    settings.BASE_DIR = tmp_path
    folder = tmp_path / "content" / "notes"
    folder.mkdir(parents=True)
    (folder / "kept.md").write_text(NOTE_FILE)
    (folder / "renamed.md").write_text(NOTE_FILE)
    import_notes()
    make("Written in admin")
    (folder / "renamed.md").unlink()

    assert "deleted renamed" in import_notes("--prune")
    assert sorted(Note.objects.values_list("slug", flat=True)) == ["kept", "written-in-admin"]
    with pytest.raises(CommandError):
        import_notes(str(folder), "--prune")


def test_files_starting_with_underscore_are_skipped(tmp_path):
    (tmp_path / "_template.md").write_text(NOTE_FILE)
    import_notes(str(tmp_path))
    assert not Note.objects.exists()


@pytest.mark.parametrize(
    "text",
    [
        "no front matter",
        "---\ntitle: x\nsummary: y\n",  # not closed
        "---\ntitle: x\n---\n",  # no summary
        "---\ntitle: x\nsummary: y\ncolour: red\n---\n",  # unknown key
        "---\ntitle: x\nsummary: y\nstatus: live\n---\n",  # bad status
        "---\ntitle: x\nsummary: y\npublished: soon\n---\n",  # bad date
    ],
)
def test_bad_files_are_rejected(tmp_path, text):
    (tmp_path / "bad.md").write_text(text)
    with pytest.raises(CommandError):
        import_notes(str(tmp_path))


def test_repository_notes_import(settings):
    import_notes()
    files = [p for p in (settings.BASE_DIR / "content" / "notes").glob("*.md") if p.name[0] != "_"]
    assert Note.objects.count() == len(files) >= 5


# Model


def test_save_renders_markdown_and_keeps_inline_svg():
    note = make("Rendered", body=NOTE_FILE.split("---\n", 2)[2])
    assert '<h2 id="first-section">First section</h2>' in note.body_html
    assert '<rect class="box"/>' in note.body_html or '<rect class="box">' in note.body_html
    assert note.reading_minutes == 1


def test_publishing_sets_published_at():
    note = make("Draft", status=Note.Status.DRAFT)
    assert note.published_at is None
    note.status = Note.Status.PUBLISHED
    note.save()
    assert note.published_at is not None


def test_listed_order_and_visibility():
    make("Old", published_at=timezone.now() - timedelta(days=9))
    make("New", published_at=timezone.now() - timedelta(days=1))
    make("Later", status=Note.Status.UPCOMING, position=2)
    make("Sooner", status=Note.Status.UPCOMING, position=1)
    make("Hidden", status=Note.Status.DRAFT)
    make("Scheduled", published_at=timezone.now() + timedelta(days=3))
    titles = list(Note.objects.listed().values_list("title", flat=True))
    assert titles == ["New", "Old", "Sooner", "Later"]


# Pages


def test_list_page_links_live_notes_and_marks_upcoming(client):
    make("Live note")
    make("Coming note", status=Note.Status.UPCOMING)
    content = client.get("/notes/").content.decode()
    assert 'href="/notes/live-note/"' in content
    assert "Coming note" in content
    assert "Soon" in content


def test_detail_page_has_article_meta(client):
    note = make("Live note", body="Hello **world**.")
    note.tags.add(Tag.objects.create(name="dbt", slug="dbt"))
    content = client.get("/notes/live-note/").content.decode()
    assert "<strong>world</strong>" in content
    assert '<meta property="og:type" content="article">' in content
    assert '<meta property="og:title" content="Live note">' in content
    assert 'href="/notes/tags/dbt/"' in content
    assert "noindex" not in content


@pytest.mark.parametrize("status", [Note.Status.DRAFT, Note.Status.UPCOMING])
def test_unpublished_notes_404_for_visitors_and_preview_for_staff(client, admin_user, status):
    make("Not yet", status=status)
    assert client.get("/notes/not-yet/").status_code == 404

    client.force_login(admin_user)
    response = client.get("/notes/not-yet/")
    assert response.status_code == 200
    assert b"Preview:" in response.content
    assert b"noindex" in response.content


def test_tag_page_filters(client):
    tag = Tag.objects.create(name="dbt", slug="dbt")
    make("Tagged").tags.add(tag)
    make("Untagged")
    content = client.get("/notes/tags/dbt/").content.decode()
    assert "Tagged" in content
    assert "Untagged" not in content
    assert client.get("/notes/tags/nope/").status_code == 404


def test_feed_lists_only_published(client):
    make("In feed")
    make("Not in feed", status=Note.Status.UPCOMING)
    content = client.get("/notes/feed/").content.decode()
    assert "In feed" in content
    assert "Not in feed" not in content


def test_sitemap_lists_pages_and_published_notes(client):
    make("Mapped")
    make("Unmapped", status=Note.Status.UPCOMING)
    content = client.get("/sitemap.xml").content.decode()
    assert "/notes/mapped/" in content
    assert "/notes/unmapped/" not in content
    assert "/projects/" in content


def test_home_tile_shows_notes(client):
    make("Live note")
    make("Coming note", status=Note.Status.UPCOMING)
    content = client.get("/").content.decode()
    assert 'href="/notes/live-note/"' in content
    # Home lists published notes only: no "Soon" rows
    assert "Coming note" not in content


def test_note_sections_build_the_contents(client):
    body = "Intro.\n\n## One & two\n\nText.\n\n### Not listed\n\n## Three\n\nText.\n\n## Four\n"
    note = make("Long note", body=body)
    assert note.sections == [("one-two", "One & two"), ("three", "Three"), ("four", "Four")]

    content = client.get("/notes/long-note/").content.decode()
    assert 'class="article container has-toc"' in content
    assert '<nav class="toc" aria-label="In this article" data-spy>' in content
    assert content.count('<a href="#three">Three</a>') == 1


def test_notes_take_their_apps_colour(client):
    make("Xref note", site="XrefCodes", body="A few words.")
    make("Hybrid note", site="tetherOps Hybrid", status=Note.Status.UPCOMING)
    make("Site note", site="ariv24.com", status=Note.Status.UPCOMING)
    make("Other note", site="Something else", status=Note.Status.UPCOMING)
    content = client.get("/notes/").content.decode()
    xref = next(r for r in content.split('<li class="nl') if "Xref note" in r)
    assert 'style="--h: 128"' in xref and "xrefcodes-logo.svg" in xref
    hybrid = next(r for r in content.split('<li class="nl') if "Hybrid note" in r)
    assert 'style="--h: 150"' in hybrid and "to-logo hybrid" in hybrid and "Hybrid</span>" in hybrid
    site = next(r for r in content.split('<li class="nl') if "Site note" in r)
    assert "--h" not in site.split(">")[0] and 'class="site-icon"' in site
    other = next(r for r in content.split('<li class="nl') if "Other note" in r)
    assert "--h" not in other.split(">")[0] and "Something else" in other

    detail = client.get("/notes/xref-note/").content.decode()
    assert '<article class="article container" style="--h: 128">' in detail
    assert "1 min read" in detail


def test_short_notes_have_no_contents(client):
    make("Short note", body="## Only one\n\nText.\n\n## And two\n")
    content = client.get("/notes/short-note/").content.decode()
    assert "has-toc" not in content
    assert "In this article" not in content


def start_here_notes():
    """Three notes to start with (oldest first in START_HERE's order) and two app notes."""
    now = timezone.now()
    for i, slug in enumerate(catalog.START_HERE):
        Note.objects.create(
            title=f"Start {i}",
            slug=slug,
            summary="s",
            status=Note.Status.PUBLISHED,
            published_at=now - timedelta(days=9 - i),
        )
    make("Ops note", site="tetherOps", published_at=now)
    make("Xref note", site="XrefCodes", published_at=now - timedelta(days=1))


def test_list_page_groups_notes(client):
    start_here_notes()
    make("Coming note", status=Note.Status.UPCOMING)
    response = client.get("/notes/")
    assert [n.title for n in response.context["start"]] == ["Start 0", "Start 1", "Start 2"]
    # In the order the apps are listed, not by date
    assert [n.title for n in response.context["rest"]] == ["Xref note", "Ops note", "Coming note"]
    content = response.content.decode()
    assert content.index("Start here") < content.index("How each app works")
    assert content.count('<li class="nl') == 6


def test_unpublished_notes_stay_out_of_start_here(client):
    start_here_notes()
    Note.objects.filter(title="Start 0").update(status=Note.Status.DRAFT)
    response = client.get("/notes/")
    assert [n.title for n in response.context["start"]] == ["Start 1", "Start 2"]
    assert "Start 0" not in response.content.decode()


def test_tag_page_is_one_list(client):
    start_here_notes()
    tag = Tag.objects.create(name="AI", slug="ai")
    Note.objects.get(title="Start 0").tags.add(tag)
    content = client.get("/notes/tags/ai/").content.decode()
    assert "Start 0" in content
    assert "Start here" not in content


def test_home_shows_the_notes_to_start_with(client):
    start_here_notes()
    content = client.get("/").content.decode()
    assert content.index("Start 0") < content.index("Start 1") < content.index("Start 2")
    assert "Ops note" not in content


def test_about_links_the_ai_note_once_published(client):
    url = 'href="/notes/from-ai-written-to-running/"'
    assert url not in client.get("/about/").content.decode()
    start_here_notes()
    assert url in client.get("/about/").content.decode()
