from .base import *

DEBUG = True
SECRET_KEY = SECRET_KEY or "dev-insecure-key"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "xrefcodes.localhost", "testserver"]

STORAGES["staticfiles"] = {
    "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
}

# runserver serves static files itself; STATIC_ROOT does not exist under the dev bind mount.
MIDDLEWARE = [m for m in MIDDLEWARE if m != "whitenoise.middleware.WhiteNoiseMiddleware"]
