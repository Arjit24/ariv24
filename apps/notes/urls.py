from django.urls import path

from . import views
from .feeds import NotesFeed

app_name = "notes"

urlpatterns = [
    path("", views.NoteListView.as_view(), name="list"),
    path("feed/", NotesFeed(), name="feed"),
    path("tags/<slug:slug>/", views.TagView.as_view(), name="tag"),
    path("<slug:slug>/", views.NoteDetailView.as_view(), name="detail"),
]
