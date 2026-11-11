from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.notes.sitemaps import HubSitemap, NoteSitemap
from config.views import healthz

sitemaps = {"pages": HubSitemap, "notes": NoteSitemap}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("healthz", healthz, name="healthz"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("notes/", include("apps.notes.urls")),
    path("", include("apps.hub.urls")),
]
