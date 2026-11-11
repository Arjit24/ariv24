from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Note


class NoteSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7
    protocol = "https"

    def items(self):
        return Note.objects.published().order_by("-published_at")

    def lastmod(self, item):
        return item.updated_at


class HubSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5
    protocol = "https"

    def items(self):
        return ["hub:home", "hub:projects", "hub:tools", "notes:list", "hub:about", "hub:contact"]

    def location(self, item):
        return reverse(item)
