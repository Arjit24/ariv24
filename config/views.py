from django.db import connection
from django.http import HttpResponse


def healthz(request):
    """Liveness check for the uptime monitor: app is up and the database answers."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return HttpResponse("ok", content_type="text/plain")
