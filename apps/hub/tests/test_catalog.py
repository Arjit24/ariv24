"""The app list every hub page reads (apps/hub/catalog.py): one entry per app must be enough."""

from pathlib import Path

import pytest
from django.conf import settings
from django.template.loader import get_template

from apps.hub import catalog

STATIC = Path(settings.BASE_DIR) / "static"


@pytest.mark.parametrize("app", catalog.ALL, ids=lambda a: a.key)
def test_each_app_is_complete(app):
    assert 0 <= app.hue <= 360
    get_template(app.icon)
    assert app.href.startswith("https://") and app.host in app.href
    assert app.built and app.cta and app.status and app.note
    # The case study on Projects
    assert app.problem and app.decisions and app.result and app.next
    if app.parent:
        assert app.parent in catalog.BY_KEY and not app.category
    else:
        assert app.category in {c.key for c in catalog.CATEGORIES}
        assert app.line and app.data and app.desc
        assert app.shot and app.shot.phone
        # The files scripts/make_shots.py makes, which the pages serve
        for name in [
            app.shot.file(w, ext) for w in app.shot.widths for ext in ("avif", "webp", "jpg")
        ]:
            assert (STATIC / name).is_file(), name
        for ext in ("avif", "webp", "jpg"):
            assert (STATIC / f"{app.shot.stem}-phone.{ext}").is_file()
    for t in app.techs:
        if t["logo"]:
            get_template(f"hub/logos/{t['logo']}.svg")


def test_keys_are_unique_and_parts_show_inside_their_app():
    assert len(catalog.BY_KEY) == len(catalog.ALL)
    assert [a.key for a in catalog.APPS] == [
        "xrefcodes",
        "orvel",
        "ginkgo",
        "tetherops",
        "sudoku",
        "chess",
    ]
    assert [a.key for a in catalog.BY_KEY["tetherops"].parts] == ["hybrid"]


def test_stack_table_lists_who_uses_what():
    rows = {r["tech"]["logo"]: [a.key for a in r["apps"]] for r in catalog.stack()}
    assert list(rows) == catalog.STACK_ORDER
    assert rows["django"] == ["xrefcodes", "orvel"]
    assert rows["fastapi"] == ["tetherops", "hybrid"]
    assert rows["javascript"] == ["ginkgo", "sudoku", "chess"]


class FakeNote:
    def __init__(self, site):
        self.site = site


@pytest.mark.parametrize(
    "site, key",
    [
        ("XrefCodes", "xrefcodes"),
        ("tetherOps", "tetherops"),
        ("tetherOps Hybrid", "hybrid"),
        ("Smart Move Chess", "chess"),
        ("ariv24.com", "site"),
        ("Retail Manager", None),
        ("", None),
    ],
)
def test_notes_map_to_their_app(site, key):
    app = catalog.app_for_note(FakeNote(site))
    assert (app.key if app else None) == key
