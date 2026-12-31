from django.http import Http404
from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView

from apps.hub import catalog

from .models import Note, Tag


class NoteListView(ListView):
    template_name = "notes/list.html"
    context_object_name = "notes"

    def get_queryset(self):
        return Note.objects.listed().prefetch_related("tags")

    def get_context_data(self, **kwargs):
        """Two groups: the notes to start with, then one per app. A tag's page stays one list."""
        context = super().get_context_data(**kwargs)
        if "tag" not in context:
            live = [n for n in context["notes"] if n.is_live]
            start = catalog.start_here(live)
            context["start"] = start
            context["rest"] = catalog.by_app(n for n in context["notes"] if n not in start)
        return context


class TagView(NoteListView):
    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs["slug"])
        return super().get_queryset().filter(tags=self.tag)

    def get_context_data(self, **kwargs):
        return super().get_context_data(tag=self.tag, **kwargs)


class NoteDetailView(DetailView):
    """Published notes for everyone; staff can also preview drafts and upcoming notes."""

    template_name = "notes/detail.html"
    context_object_name = "note"

    def get_queryset(self):
        return Note.objects.prefetch_related("tags")

    def get_object(self, queryset=None):
        note = super().get_object(queryset)
        if not note.is_live and not self.request.user.is_staff:
            raise Http404
        return note

    def get_context_data(self, **kwargs):
        note = self.object
        more = Note.objects.listed().exclude(pk=note.pk)[:3]
        return super().get_context_data(more=more, **kwargs)
