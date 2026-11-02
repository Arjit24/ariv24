import json
import urllib.request

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class WorkerEmailBackend(BaseEmailBackend):
    """Sends contact messages through the Cloudflare Worker in deploy/contact-worker.

    The Worker only delivers to the address verified in Cloudflare Email Routing, so this backend
    ignores each message's recipients and sends just the subject, text and Reply-To.
    """

    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            try:
                self._post(message)
                sent += 1
            except Exception:
                if not self.fail_silently:
                    raise
        return sent

    def _post(self, message):
        payload = json.dumps(
            {
                "subject": message.subject,
                "text": message.body,
                "reply_to": message.reply_to[0] if message.reply_to else "",
            }
        ).encode()
        request = urllib.request.Request(
            settings.CONTACT_WORKER_URL,
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {settings.CONTACT_WORKER_SECRET}",
                "Content-Type": "application/json",
                "User-Agent": "ariv24-contact",
            },
        )
        # urlopen raises HTTPError for 4xx/5xx, so a rejected message reaches the view as a failure.
        with urllib.request.urlopen(request, timeout=10):
            pass
