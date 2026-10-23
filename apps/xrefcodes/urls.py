from django.urls import path

from . import views

app_name = "xrefcodes"

urlpatterns = [
    path("", views.ComingSoonView.as_view(), name="home"),
]
