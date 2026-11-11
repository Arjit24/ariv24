from django.contrib.syndication.views import Feed
from django.urls import reverse_lazy

from .models import Note


class NotesFeed(Feed):
    title = "Ariv24 notes"
    link = reverse_lazy("notes:list")
    description = "Write-ups on how the Ariv24 tools are built and run."

    def items(self):
        return Note.objects.published().order_by("-published_at")[:20]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.summary

    def item_pubdate(self, item):
        return item.published_at

    def item_updateddate(self, item):
        return item.updated_at

    def item_categories(self, item):
        return [tag.name for tag in item.tags.all()]
