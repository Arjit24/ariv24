from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "hub"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("projects/", views.ProjectsView.as_view(), name="projects"),
    # The Apps page was folded into Projects on 2026-12-18
    path("tools/", RedirectView.as_view(pattern_name="hub:projects", permanent=True)),
    path("apps/", RedirectView.as_view(pattern_name="hub:projects", permanent=True)),
    path("now/", views.NowView.as_view(), name="now"),
    path("about/", views.AboutView.as_view(), name="about"),
    # Contact is now the last section of About
    path("contact/", RedirectView.as_view(url="/about/#contact", permanent=True)),
]
