import logging

from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import FormView, TemplateView

from apps.notes.models import Note

from .forms import ContactForm

logger = logging.getLogger(__name__)

CONTACT_LIMIT = 5  # messages per client IP per hour


class HomeView(TemplateView):
    template_name = "hub/home.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(notes=Note.objects.listed()[:3], **kwargs)


class ProjectsView(TemplateView):
    template_name = "hub/projects.html"


class ToolsView(TemplateView):
    template_name = "hub/tools.html"


def client_ip(request):
    # Caddy sets X-Forwarded-For to the address it saw, so the last entry is the one to trust.
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return forwarded.split(",")[-1].strip() or request.META.get("REMOTE_ADDR", "")


class AboutView(FormView):
    """About, with the contact form at #contact (/contact/ redirects there).

    Emails each message to CONTACT_TO_EMAIL. Nothing is stored; message text is never logged.
    """

    template_name = "hub/about.html"
    form_class = ContactForm

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            enabled=settings.CONTACT_FORM_ENABLED, sent="sent" in self.request.GET, **kwargs
        )

    def post(self, request, *args, **kwargs):
        if not settings.CONTACT_FORM_ENABLED:
            return redirect(reverse("hub:about") + "#contact")
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        done = redirect(reverse("hub:about") + "?sent#contact")
        data = form.cleaned_data
        if data["website"]:
            return done  # a bot; act as if it worked

        key = f"contact:{client_ip(self.request)}"
        cache.add(key, 0, 3600)
        if cache.incr(key) > CONTACT_LIMIT:
            form.add_error(None, "That’s a lot of messages at once. Please try again later.")
            return self.form_invalid(form)

        message = EmailMessage(
            subject=f"Ariv24 contact: {data['name'][:80]}",
            body=(
                f"From: {data['name']} <{data['email']}>\n"
                "Sent with the contact form on ariv24.com.\n\n"
                f"{data['message']}\n"
            ),
            to=[settings.CONTACT_TO_EMAIL],
            reply_to=[data["email"]],
        )
        try:
            message.send()
        except Exception as exc:  # noqa: BLE001 - any mail failure gets the same answer
            logger.warning("Contact email failed: %s", type(exc).__name__)
            form.add_error(None, "Your message couldn’t be sent just now. Please email me instead.")
            return self.form_invalid(form)
        return done
