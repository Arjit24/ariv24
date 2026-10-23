from django.conf import settings


def site_owner(request):
    return {"site_owner": settings.SITE_OWNER}
