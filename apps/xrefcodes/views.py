from django.views.generic import TemplateView


class ComingSoonView(TemplateView):
    template_name = "xrefcodes/coming_soon.html"
