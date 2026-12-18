from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import staticfiles_storage
from django.db import connection
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse


def healthz(request):
    """Liveness check for the uptime monitor: app is up and the database answers."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return HttpResponse("ok", content_type="text/plain")


def robots_txt(request):
    """The hub's robots.txt: everything public may be crawled, and it points at the sitemap."""
    sitemap = request.build_absolute_uri(reverse("sitemap"))
    lines = ["User-agent: *", "Disallow: /admin/", "", f"Sitemap: {sitemap}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


def favicon(request):
    """Browsers and feed readers ask for /favicon.ico whatever the page says; send them the icon."""
    return redirect(staticfiles_storage.url("img/favicon.svg"))


def apple_touch_icon(request):
    """iOS and some unfurlers fetch /apple-touch-icon.png and don't follow redirects; serve it."""
    path = finders.find("img/apple-touch-icon.png")
    if not path:
        raise Http404
    response = FileResponse(open(path, "rb"), content_type="image/png")
    response["Cache-Control"] = "public, max-age=86400"
    return response


def xref_not_found(request, exception):
    """404 for the XrefCodes host, which has none of the hub's pages to link to."""
    return render(request, "xrefcodes/404.html", status=404)
