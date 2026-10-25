from django.views.generic import TemplateView

# Planned write-ups, shown as "Soon" until the notes app exists.
PLANNED_NOTES = [
    {
        "title": "How I built XrefCodes",
        "summary": "From official code files to value sets, cohorts and SQL.",
    },
    {
        "title": "Hosting Django on one small server",
        "summary": "Docker Compose, Caddy, backups and deploys.",
    },
]


class HomeView(TemplateView):
    template_name = "hub/home.html"
    extra_context = {"notes": PLANNED_NOTES}


class ProjectsView(TemplateView):
    template_name = "hub/projects.html"


class ToolsView(TemplateView):
    template_name = "hub/tools.html"


class NotesView(TemplateView):
    template_name = "hub/notes.html"
    extra_context = {"notes": PLANNED_NOTES}


class AboutView(TemplateView):
    template_name = "hub/about.html"


class ContactView(TemplateView):
    template_name = "hub/contact.html"
