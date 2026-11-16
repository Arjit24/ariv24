from django.urls import include, path

from config.views import healthz

# The default 404 page links to hub pages, which this host does not have.
handler404 = "config.views.xref_not_found"

urlpatterns = [
    path("healthz", healthz, name="healthz"),
    path("", include("apps.xrefcodes.urls")),
]
