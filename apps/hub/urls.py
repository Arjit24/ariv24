from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "hub"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("projects/", views.ProjectsView.as_view(), name="projects"),
    path("tools/", views.ToolsView.as_view(), name="tools"),
    path("apps/", RedirectView.as_view(pattern_name="hub:tools", permanent=True)),
    path("notes/", views.NotesView.as_view(), name="notes"),
    path("about/", views.AboutView.as_view(), name="about"),
    path("contact/", views.ContactView.as_view(), name="contact"),
]
