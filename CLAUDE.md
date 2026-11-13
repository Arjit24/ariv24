# Ariv24

Portfolio hub (`ariv24.com`) and healthcare code search (`xrefcodes.com`) in one Django project.
The full roadmap is in `PROJECT_PLAN.md`; update it as decisions are made.

## Architecture

- One Django project, one app per tool under `apps/`, one Docker deployment.
- `config/middleware.py` picks the URLconf by host: `xrefcodes.com` → `config/urls_xref.py`,
  everything else → `config/urls_hub.py`. A new tool domain = one entry in `HOSTS`.
- Settings: `config/settings/{base,dev,prod}.py`. Secrets come from env vars only.
- Stack: Python 3.12, Django 5.2, Postgres 16, gunicorn + WhiteNoise, Docker Compose on a shared Netcup VPS (HTTPS via the shared Caddy in `/srv/proxy`; see `docs/DEPLOY.md`).
- Design tokens: xrefcodes.com uses `static/css/tokens.css` + `base.css`; the hub (ariv24.com and notes) uses its own
  `static/css/hub/tokens.css` + `hub/base.css` (Hallmark's Ink theme in Geist: plain black on white, a hueless dark mode,
  hairlines, one teal that means live or open). Home is a one-screen bento (`home.html` + `css/home.css`). `base_hub.html` swaps them in through the `styles` block.
  The hub tokens also define the older names (`--text`, `--border`, `--accent`…) so notes diagrams keep working.
- Notes (`apps/notes`): Markdown files in `content/notes/` are the source; `manage.py import_notes --prune`
  loads them on every deploy, only overwrites a note when its file changes, and deletes notes whose
  file was removed (notes written only in the admin are kept). Status is
  `draft`, `upcoming` (listed as Soon) or `published`. Diagrams are inline SVG using the classes in
  `apps/notes/static/notes/notes.css`; copy `content/notes/_template.md` to start one.

## Running locally

Python 3.12 is not installed on the host; everything runs in Docker.

```bash
cp .env.example .env    # first time only, then edit secrets
docker compose up --build
```

- Hub: http://localhost:8000 · XrefCodes: http://xrefcodes.localhost:8000
- Tests: `docker compose run --rm web pytest`
- Lint/format: `docker compose run --rm web ruff check . && docker compose run --rm web ruff format .`

`COMPOSE_FILE` in `.env` layers `docker-compose.dev.yml` (runserver, live reload; no proxy network).
On the server, `.env` omits it so only the production `docker-compose.yml` is used.

## Conventions

- PEP 8, formatted with `ruff` (lint + format).
- Keep apps self-contained (own urls, templates, static).
- Tests with `pytest-django` for non-trivial logic, especially converters and parsers.
- Server-rendered templates + HTMX; vanilla JS for client-side tools; no heavy frontend frameworks.
- No PHI stored or logged; no analytics that capture user-entered content.
- Every public tool page has: purpose, example input, privacy note, link back to the hub.
- Minimal dependencies, pinned in `requirements/`.
- Commit small, meaningful changes.
- Licensed code sets (CPT, SNOMED CT, RxNorm) must not be served publicly until licensing is verified.
