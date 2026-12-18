from django import template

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
