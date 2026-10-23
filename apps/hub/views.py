from django.views.generic import TemplateView


class HomeView(TemplateView):
    template_name = "hub/home.html"


class AppsView(TemplateView):
    template_name = "hub/apps.html"


class AboutView(TemplateView):
    template_name = "hub/about.html"


class ContactView(TemplateView):
    template_name = "hub/contact.html"
