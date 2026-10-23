FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# prod by default; the dev compose file builds with REQUIREMENTS=dev
ARG REQUIREMENTS=prod
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/${REQUIREMENTS}.txt

COPY . .
RUN DJANGO_SETTINGS_MODULE=config.settings.prod \
    DJANGO_SECRET_KEY=build python manage.py collectstatic --noinput

RUN useradd --create-home app && chown -R app /app
USER app
