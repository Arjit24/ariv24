from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "hub"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("projects/", views.ProjectsView.as_view(), name="projects"),
    path("tools/", views.ToolsView.as_view(), name="tools"),
    path("apps/", RedirectView.as_view(pattern_name="hub:tools", permanent=True)),
    path("about/", views.AboutView.as_view(), name="about"),
    # Contact is now the last section of About
    path("contact/", RedirectView.as_view(url="/about/#contact", permanent=True)),
]
