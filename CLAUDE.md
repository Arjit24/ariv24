# Ariv24

Portfolio hub (`ariv24.com`) and healthcare code search (`xrefcodes.com`) in one Django project.
The full roadmap is in `PROJECT_PLAN.md`; update it as decisions are made.

## Architecture

- One Django project, one app per tool under `apps/`, one Docker deployment.
- `config/middleware.py` picks the URLconf by host: `xrefcodes.com` → `config/urls_xref.py`,
  everything else → `config/urls_hub.py`. A new tool domain = one entry in `HOSTS`.
- Settings: `config/settings/{base,dev,prod}.py`. Secrets come from env vars only.
- Stack: Python 3.12, Django 5.2, Postgres 16, gunicorn + WhiteNoise, Docker Compose on a shared Netcup VPS (HTTPS via the shared Caddy in `/srv/proxy`; see `docs/DEPLOY.md`).
- Design tokens: xrefcodes.com uses `static/css/tokens.css` + `base.css` (Geist). The hub (ariv24.com and notes) uses
  `static/css/hub/tokens.css` + `hub/site.css` in two layouts a visitor switches (`html[data-v]`, kept in localStorage
  `layout`, applied before paint in `base_hub.html`): **A** (default) warm paper, app lists beside a live preview;
  **B** cool paper, one colour panel per app. Both are set in Atkinson Hyperlegible Next, with JetBrains Mono for
  code. Fonts are self-hosted (`static/fonts/`, OFL); no third-party requests. `static/js/hub.js` runs the switch, category chips, A's preview and the section highlight.
  The hub tokens also define the older names (`--text`, `--border`, `--accent`…) so notes diagrams keep working.
- Apps: one list in `apps/hub/catalog.py` feeds every hub page (Home, Projects, About, 404, notes). Projects holds a
  short case study per app (Apps at `/tools/` redirects there). A new app is one `App` entry (key, category, hue,
  icon partial, screenshot in `static/img/shots/` plus `scripts/make_shots.py`, texts, case study, status, stack); each element showing it gets
  `style="--h: N"` and the CSS derives its tints. Notes map `note.site` to an app (`NOTE_SITES`) for icon and hue.
  Stack logos are Simple Icons (CC0) in `templates/hub/logos/`.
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
