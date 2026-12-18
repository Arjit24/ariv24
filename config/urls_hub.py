from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.notes.sitemaps import HubSitemap, NoteSitemap
from config.views import apple_touch_icon, favicon, healthz, robots_txt

sitemaps = {"pages": HubSitemap, "notes": NoteSitemap}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("healthz", healthz, name="healthz"),
    path("robots.txt", robots_txt, name="robots"),
    path("favicon.ico", favicon, name="favicon"),
    path("apple-touch-icon.png", apple_touch_icon, name="apple_touch_icon"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("notes/", include("apps.notes.urls")),
    path("", include("apps.hub.urls")),
]
