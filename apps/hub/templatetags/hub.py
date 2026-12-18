from django import template
from django.templatetags.static import static

from apps.hub.catalog import app_for_note

register = template.Library()


@register.filter
def note_app(note):
    """The app a note is about (its icon and hue), or None."""
    return app_for_note(note)


@register.simple_tag
def hub_apps():
    """The apps, for pages whose view passes none (the 404)."""
    from apps.hub.catalog import APPS

    return APPS


@register.inclusion_tag("hub/_picture.html")
def shot(app, sizes="100vw", loading="lazy"):
    """An app's screen as a <picture>: AVIF, then WebP, then JPEG, each at 720 px and full
    width, and on phones the readable crop. The files come from scripts/make_shots.py."""
    s = app.shot
    full = s.widths[-1]

    def srcset(ext):
        return ", ".join(f"{static(s.file(w, ext))} {w}w" for w in s.widths)

    return {
        "shot": s,
        "sizes": sizes,
        "loading": loading,
        "avif": srcset("avif"),
        "webp": srcset("webp"),
        "jpg": srcset("jpg"),
        "src": static(s.file(full, "jpg")),
        "phone": {
            "avif": static(f"{s.stem}-phone.avif"),
            "webp": static(f"{s.stem}-phone.webp"),
            "jpg": static(f"{s.stem}-phone.jpg"),
        }
        if s.phone
        else None,
    }
