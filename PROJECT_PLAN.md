# Ariv24 Hub + XrefCodes — Project Plan

> Drop this file in the repo root. Tell Claude Code: "Read PROJECT_PLAN.md and start with Phase 0." For persistent instructions, copy the **Conventions** and **Architecture** sections into `CLAUDE.md`.

---

## 1. Goals

1. **Portfolio hub** for interviews: shows who I am, what I build, how I think.
2. **Free, lightweight tools** (healthcare-data focused) that can rank on search and bring traffic.
3. **Possible side income later**: paid API/limits for xrefcodes, consulting leads, donations.

Portfolio first; income is a bonus.

## 2. Domains

| Domain | Purpose |
|---|---|
| `xrefcodes.com` | Already owned. Healthcare code search + value set creator. |
| `ariv24.com` | Already owned. Personal portfolio hub: notes, tools index, projects. |

## 3. Naming: what to call the "blog"

Don't call it a blog. Section names:
- **Tools** — the free apps
- **Notes** (or **Writing**) — posts, write-ups, how-I-built-it
- **Projects** — case studies (xrefcodes first)

Hub tagline ideas: "Data tools, notes and projects." / "Building data tools and the systems around them." (not healthcare-only; healthcare is one featured area)

### Landing page design direction (bento grid)

**Concept:** one fluid CSS Grid of rounded tiles of different sizes; each tile carries one idea and links to something real. The page should feel calm, modern and fast, not like a template.

**Tiles (suggested):**
1. **Hero (large):** name, one-line pitch, two buttons (Projects, Contact)
2. **XrefCodes (large):** screenshot or mini-preview, one-line description, link to xrefcodes.com
3. **dbt Orchestrator (large):** small inline SVG of a DAG, one-line description, link to its project page
4. **Query Lab** and **Terminology mapper:** medium tiles with a "coming soon" badge until live
5. **Retail app:** medium tile (demo link once demo mode exists)
6. **Latest notes:** tile listing the 3 newest posts
7. **Stack:** small tile with tech icons (Python, Django, Postgres, Snowflake, dbt, Docker)
8. **About:** small tile with name, short bio, optional photo (never the child's)
9. **Links:** GitHub, LinkedIn, email
10. Optional: theme toggle tile

**Layout rules:**
- `display: grid` with 4 columns on desktop, 2 on tablet, 1 on mobile; tiles span 1-2 columns and 1-2 rows; `grid-auto-flow: dense` to avoid holes
- Fluid sizing: `clamp()` for type and spacing, `minmax()` / `auto-fit` for columns, container queries so tile content adapts to its own size
- Consistent gap (e.g. 12-16px) and large radius (20-28px)

**Visual style (Geist-inspired, per vercel.com/geist):**
- Direction: the Geist look: high-contrast black/white surfaces, a gray ramp, hairline 1px borders, faint background grid lines, Geist Sans for text and Geist Mono for code. Build it in plain CSS; do **not** use the React-only `@vercel/geistcn` components, and do not use Vercel logos or branding (the site must not look like an official Vercel page)
- Design tokens as CSS variables (surface, border, text, muted, accent, status colors), with full light and dark themes: follow `prefers-color-scheme` and add a manual toggle that remembers the choice
- One accent color (blue), neutral surfaces, soft hover states; tile radius about 18px, inner elements about 10px, pills fully rounded
- **Self-host Geist Sans and Geist Mono** (confirm the license on the Geist font page) for speed and privacy; keep a system-font fallback stack
- Share the same tokens with the xrefcodes site so both feel like one family

**Animations (all disabled under `prefers-reduced-motion`):**
- One orchestrated entrance: tiles settle in once on page load, staggered by 70ms
- XrefCodes tile: a mini search types sample codes and shows results, then loops (pauses when off-screen)
- dbt Orchestrator tile: SVG job graph where nodes run and turn green in dependency order and dashed lines flow along the edges
- Query Lab tile: a "Parsed and checked" chip appears after the SQL; Terminology Mapper tile: confidence bars fill; Retail tile: bars rise and fall
- Stack tile: slow marquee that pauses on hover
- Cursor spotlight on tile hover; border-color change only (no lift or scale)
- Animations show what each project does; avoid decorative motion that doesn't

**Page flow (decided 2026-10-22):** the bento is the top section only. Below it, a **Projects** section (`#projects`) has one block per live app (`#xrefcodes`, `#retail`): icon, status badge, one-line pitch, 3-4 feature lines, privacy or status note, stack chips, and a small looping demo beside the copy (XrefCodes: "how it works" steps ending in generated SQL; Retail: a stock ledger that purchase orders and sales invoices move). The page ends with a "Working on something similar?" contact band. Bento tiles link to their block on the page. Full case studies go on `/projects/<slug>/` later and get linked from each block; new apps get a block only once they are real.

**Apps, categories and the home page (decided 2026-12-17, mocked in `design/concepts/m` to `p`):** the hub's entries are called **apps**, not tools (Ginkgo alone holds 57 tools): the nav and page title say Apps, while the page stays at `/tools/`; the nav reads Apps, Projects, Notes, About. Every hub page groups the apps in three categories, in this order and with these section ids: **Business** (`#business`: XrefCodes, Orvel), **Data tools** (`#data-tools`: Ginkgo, tetherOps) and **Fun** (`#fun`: Sudoku Solver). Nothing counts the apps, so adding one never makes a category look small. The home page is brand first: one screen with the mark and the headline, then **The work** (one large row per category naming its apps as chips; a chip opens the app, the row leads to that category on Projects), then **How I build** (three principles, each with where it shows in the apps, and the stack), then Notes, Projects and Say hello in three columns. The Apps and Projects pages have a heading per category and a category menu under the page head (`hub/_cat_nav.html`). tetherOps Hybrid is part of tetherOps, not an app of its own: no home chip or Apps row, a link from tetherOps' Apps row, and its write-up follows tetherOps' with a "Part of tetherOps" label. Ginkgo shows as a suite (its 9 areas with tool counts; on Projects, a 3 × 3 grid in its logo's dot order plus browser, `kit` and MCP), and its icon's picked dot moves through the areas in their colours as on ginkgo.ariv24.com (CSS only, still under reduced motion).

**Contact (decided 2026-11-01):** the public address is `contact@ariv24.com`, forwarded to Gmail by Cloudflare Email Routing. The About page ends with a form at `/about/#contact` (About and contact merged 2026-12-17, mocked in `design/concepts/r`; `/contact/` redirects there, since a bio-less About page alone was a dead end) that emails each message (Reply-To the visitor) and stores nothing; it has a honeypot and a limit of 5 messages per IP per hour. Sending goes through a Cloudflare Worker (`deploy/contact-worker`, Email Routing's `send_email` binding to the verified Gmail address), so mail stays on Cloudflare with no extra provider. The form only shows once `CONTACT_WORKER_URL` (or an SMTP `EMAIL_HOST`) is set. Setup in `docs/DEPLOY.md` §7.

**Two layouts, A and B (decided 2026-12-17, mocked in `design/concepts/t`, ported the same day):** the hub has two looks a visitor switches between with a control in the header, kept in localStorage and applied before paint: **A** (default), a warm off-white page with the app list beside the selected app's whole screenshot; **B**, a cool white page with one colour panel per app. Calm and plain: no metaphors, no invented numbering; the apps keep their original icons, and each app's own hue (`--h`) colours it wherever it appears, notes included. Screenshots are shown whole, never cropped. Home runs: apps (what each does and what happens to your data), the XrefCodes code-list-to-SQL example, real screenshots, the Sudoku guesses chart on a log scale, what they're built with, notes, contact. Projects and About show each app's and the site's stack. The apps live in one list (`apps/hub/catalog.py`) so a new app is one entry. Both layouts are set in Atkinson Hyperlegible Next (chosen 2026-12-18 over Onest and Figtree, which read as Google-themed), with JetBrains Mono for code; both fonts are self-hosted. This replaces the Ink/Geist hub, the bento home and the category menu (`hub/_cat_nav.html`) described above; the category ids (`#business`, `#data-tools`, `#fun`) stay. **Smart Move Chess** (chess.ariv24.com) joined Fun on 2026-12-31 as the sixth app; layout B's panels went from five to three across so six fill two even rows.

**Review fixes (decided 2026-12-18, mocked in `design/concepts/u`, one switch per change):** after the 2026-12-18 review (`docs/PORTFOLIO_FIXES_PLAN.md` §4).
- **Layouts:** both A and B stay, with the visitor switch. Panel-only was offered and declined.
- **Projects are case studies**, one per app: the problem, key decisions, where it stands (real numbers only, from the apps, their repos and notes), what's next, then Your data, Built with and the app's published notes (matched by `Note.site`). The copy lives in `apps/hub/catalog.py` (`problem`, `decisions`, `result`, `next`); the old feature lists are gone. tetherOps Hybrid gets its own short case study inside tetherOps'.
- **Apps folded into Projects:** one page, called **Projects**, at `/projects/`. `/tools/` and `/apps/` answer 301 to it; the nav reads Projects, Notes, About; the sitemap drops `/tools/`. This replaces the 2026-12-17 Apps page above.
- **Category chips** stay as a filter on Home and Projects (where they also filter the index), without counts. XrefCodes stays in Business.
- **tetherOps Hybrid** is named in full wherever it shows (no short label).
- **Sudoku chart:** says why Logic plus guessing and Dancing Links tie at 172 (each counts a guess only at a real branch point).
- **Home lists published notes only**, with no "Soon" rows; the Notes page still shows upcoming ones.
- **Audience: people hiring first (decided 2026-12-18, replacing the consulting pitch; on the pages 2026-12-24).** Home closes with "See how they were built", Projects with "Want to talk about any of these?", and About has "How I choose what to build". Clients get one line in About's "Get in touch". "How this site runs" moved into the hosting note. No personal details.
- **Now page** (built 2026-12-24) at `/now/`, between Notes and About in the nav: what shipped lately, what's next for each app, and ideas not started. "Next" is each app's `next` line from `apps/hub/catalog.py`, so it can't disagree with Projects; the rest is `NOW_LATELY` and `NOW_IDEAS` there, with `NOW_UPDATED` as the date shown. No promised dates, and unlaunched apps aren't named.
- **Screenshots** are served as `<picture>`: AVIF, then WebP, then JPEG, at 720 px and full width with `srcset`/`sizes`, lazy-loaded, with width and height set; on phones (≤ 600 px) a readable crop of each screen. `scripts/make_shots.py` makes them from the source JPEGs in `static/img/shots/` (run it in a throwaway container; Pillow is not a site dependency). Layout A's preview swaps a plain `<img>`, so it uses the full-width WebP. About 738 KB of JPEG becomes about 146 KB of AVIF on desktop. This relaxes "screenshots are shown whole, never cropped" for phones only.

**Reference prototype:** `design/bento-landing-prototype.html` (single file with light/dark theme, bento grid, all animations above, responsive down to mobile). Split it into `tokens.css`, `hub.css`, `hub.js` and `templates/hub/home.html` in Phase 3, and replace the placeholders (name, links, notes)

**Quality bar:**
- Semantic HTML (landmarks, one `h1`, headings per tile), whole-tile links with clear focus rings, WCAG AA contrast, keyboard friendly
- No heavy JS: plain CSS plus a few lines of vanilla JS; no build step required (Tailwind via the standalone CLI is optional)
- Real content only (no lorem ipsum); optimized WebP screenshots with width/height set; Open Graph tags on every hub page and note with one share image (`static/img/og/default.png`, 1200×630); Lighthouse 90+ on all four scores
- Deliverables: `templates/hub/home.html`, `templates/base.html`, `static/css/tokens.css`, `static/css/hub.css`

## 4. Architecture

**One Django project, many small apps, one Docker deployment, host-based routing for multiple domains.**

- `ariv24.com` → hub, notes, tools index, small tools
- `xrefcodes.com` → xrefcodes app served at the root
- A new tool gets its own domain later by adding one entry to the host map. No rebuild of the project structure.

### Stack

- Python 3.12, Django 5.x
- Postgres 16
- gunicorn + WhiteNoise (static files)
- Caddy (reverse proxy, automatic HTTPS)
- Docker Compose on a Netcup VPS
- Cloudflare free tier in front (optional, later)
- GitHub Actions for deploy
- Umami or Plausible for privacy-friendly analytics
- Redis/Celery only if a tool needs background jobs
- Frontend: Django templates + HTMX / vanilla JS. Prefer **client-side JS** for lightweight tools (zero server cost, no data leaves the browser).

### Repo layout

```
ariv24/
├── CLAUDE.md
├── PROJECT_PLAN.md
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── dev.py
│   │   └── prod.py
│   ├── urls_hub.py
│   ├── urls_xref.py
│   ├── middleware.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── hub/            # home, about, contact, tools index
│   ├── notes/          # blog posts (Markdown, admin-managed)
│   ├── xrefcodes/      # code search + value set creator
│   ├── ai/             # shared AI foundation (LLM client, schemas, evals, limits)
│   ├── querylab/       # Query Lab: NL→SQL, dialect translator, explain, CQL→SQL
│   ├── termmap/        # Terminology mapping assistant
│   ├── csvtools/       # CSV uploader / converters
│   └── hl7viewer/      # future
├── templates/
│   ├── base.html
│   ├── hub/
│   └── xrefcodes/
├── static/
├── requirements/
│   ├── base.txt
│   ├── dev.txt
│   └── prod.txt
├── Dockerfile
├── docker-compose.yml
├── Caddyfile
├── .env.example
├── .github/workflows/deploy.yml
└── manage.py
```

### Host-based routing — `config/middleware.py`

```python
class HostURLConfMiddleware:
    """Pick the URLconf based on the request's domain."""

    HOSTS = {
        "xrefcodes.com": "config.urls_xref",
        "www.xrefcodes.com": "config.urls_xref",
    }
    DEFAULT = "config.urls_hub"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host().split(":")[0].lower()
        request.urlconf = self.HOSTS.get(host, self.DEFAULT)
        return self.get_response(request)
```

Place it right after `SecurityMiddleware` and `WhiteNoiseMiddleware` in `MIDDLEWARE`.

For local dev, test the second domain with `xrefcodes.localhost:8000` (browsers resolve `*.localhost`), and add it to `ALLOWED_HOSTS` in `dev.py`.

### Production settings (`prod.py`)

```python
import os
from .base import *

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = ["ariv24.com", "www.ariv24.com", "xrefcodes.com", "www.xrefcodes.com"]
CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
STATIC_ROOT = BASE_DIR / "staticfiles"
```

All secrets and DB credentials come from environment variables. Never commit `.env`.

### Hub URLs (`urls_hub.py`)

```
/                       home / portfolio
/apps/                  launch-board list of apps; the header's "Apps" link (decided 2026-10-22)
/about/
/now/
/projects/              case studies
/notes/                 posts
/notes/<slug>/
/tools/                 index of all tools
/tools/cql-to-sql/
/tools/csv-tools/
/tools/hl7-viewer/
/contact/
/rss.xml
/sitemap.xml
```

### XrefCodes URLs (`urls_xref.py`)

```
/                       search
/code/<system>/<code>/  code detail
/valuesets/             list / create
/valuesets/<id>/        view, edit, export
/api/...                (later) public API
```

Cross-link: hub Tools page → `xrefcodes.com`; xrefcodes footer → "Built by Ariv24".

### Docker Compose

```yaml
services:
  web:
    build: .
    command: gunicorn config.wsgi:application -b 0.0.0.0:8000 --workers 3
    env_file: .env
    depends_on: [db]
    restart: unless-stopped
  db:
    image: postgres:16
    env_file: .env
    volumes: [pgdata:/var/lib/postgresql/data]
    restart: unless-stopped
  caddy:
    image: caddy:2
    ports: ["80:80", "443:443"]
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
      - caddy_data:/data
    depends_on: [web]
    restart: unless-stopped
volumes:
  pgdata: {}
  caddy_data: {}
```

### Caddyfile

```
ariv24.com, xrefcodes.com {
    encode gzip zstd
    reverse_proxy web:8000
}
www.ariv24.com {
    redir https://ariv24.com{uri} permanent
}
www.xrefcodes.com {
    redir https://xrefcodes.com{uri} permanent
}
```

DNS: A records for both domains (and `www`) → Netcup server IP. If Cloudflare is added later, set SSL mode to "Full (strict)".

### Dockerfile (starting point)

```dockerfile
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/prod.txt
COPY . .
RUN DJANGO_SETTINGS_MODULE=config.settings.prod \
    DJANGO_SECRET_KEY=build python manage.py collectstatic --noinput
```

### Server setup checklist (Netcup VPS)

- Non-root sudo user, SSH keys only, disable password login
- `ufw` allow 22, 80, 443 only
- `unattended-upgrades` enabled
- Docker + Docker Compose plugin installed
- Nightly `pg_dump` to off-server storage (Cloudflare R2 via `restic`, decided 2026-10-25); **test a restore once**
- Uptime monitor (UptimeRobot / Better Stack free tier)

### Deploy (GitHub Actions)

On push to `main`: SSH to the server, then

```bash
cd /srv/ariv24 && git pull && \
docker compose up -d --build && \
docker compose exec -T web python manage.py migrate --noinput
```

Store SSH key and host as GitHub secrets.

## 5. Healthcare-specific cautions

- **Never process PHI on the server.** Prefer in-browser parsing. If files must be uploaded, delete immediately and state that on the page. Add a visible notice: "Don't upload real patient data."
- **Code set licensing.** ICD-10-CM and LOINC are generally fine to use. **CPT is AMA-licensed.** SNOMED CT and RxNorm go through UMLS licensing. **Verify terms before publicly serving any licensed content** in xrefcodes.
- Add a short disclaimer: tools are for informational/development use, not clinical decisions.

## 6. Tool backlog

**Flagship / deep tools (focus here)**
1. **XrefCodes** — code search, value set creator, value set → SQL/CQL, NDC lookup, eCQM explorer, value set diff (all inside xrefcodes)
2. **Query Lab (with AI)** — see section 7
3. **Terminology mapping assistant (with AI)** — see section 7
4. **Retail management app** (existing Django app: orders, quotations, inventory, products, customers, vendors; multi-user, employees only) — add a public demo mode with seeded fake data and a "reset demo" button; later optional AI layer (vendor invoice ingestion, ask-your-data)

5. **dbt Orchestrator (Snowflake-native)** — shipped first as **tetherOps** for dbt Cloud at `tetherops.ariv24.com` (separate repo `dbt-orchestrator`, invite-only demo; listed on Projects and Tools since 2026-10-31). Original idea: visual DAG builder, trigger and monitor for dbt jobs on Snowflake; see section 7.4

**Supporting tools (build after flagships)**
5. HL7 v2 message viewer/parser (client-side)
6. FHIR JSON validator / pretty-printer / resource viewer (client-side)
7. NPI lookup (free NPPES API)
8. CSV Toolkit (convert, profile, compare, dedupe; client-side)
9. SQL → ER diagram (Mermaid)

**Maybe later**
- CSV/JSON → `CREATE TABLE` DDL and Django model generator
- Webhook inspector / mock API server
- In-browser SQL playground (DuckDB-WASM)
- CSV data contracts / validation engine
- X12 837/835 viewer
- Generic utilities (regex, cron, JWT, etc.): low value now that AI covers them; only as cheap extras

**Dropped:** ICD-9 → ICD-10 crosswalk, lab unit converter.

**Principle:** fewer, deeper tools. Favor things with state, rules, authoritative data or privacy needs that a chatbot cannot replace. Each flagship gets a write-up of the design decisions.

## 7. Flagship tool designs (AI and data engineering)

Sections 7.1-7.3 are AI tools. AI handles the fuzzy part (interpreting, retrieving, suggesting). Deterministic code handles the strict part (parsing, validating, enforcing). **The AI is never the source of truth.**

### 7.1 Shared AI foundation (`apps/ai`)

- Thin provider wrapper around the LLM API; model name and keys come from settings / env vars
- **Structured output only:** define a JSON schema (pydantic) per task; validate every response; retry once on invalid output; otherwise fail gracefully
- Prompt templates live in the repo and are versioned; each call logs prompt version, model, tokens, latency and cost (not user content unless the user opts in)
- **Cost and abuse control:** per-IP/session rate limits, a daily budget cap, a kill-switch env var, small/cheap model by default, response caching. Optional "bring your own API key" mode
- **Prompt-injection stance:** pasted/uploaded text is untrusted data, never instructions; the model gets no tools with side effects
- **Eval harness (`evals/`):** golden datasets plus a pytest runner that reports accuracy per task; run when a prompt or model changes. Publish the results on the tool page and in a write-up

### 7.2 Query Lab (`apps/querylab`)

Features:
1. **Natural language → SQL.** The user pastes a schema (DDL) or picks a sample schema. The model sees the schema only, never data
2. **SQL dialect translation** (Postgres, MySQL, SQL Server, SQLite, BigQuery, etc.). Use `sqlglot` first; use AI only where sqlglot cannot translate, and flag those parts clearly
3. **Explain this query.** Deterministic breakdown from the `sqlglot` AST (tables, joins, filters, aggregations) plus a plain-English summary from the model
4. **CQL → SQL.** Rule-based converter for a clearly documented subset; unsupported constructs return clear errors. AI is optional and only explains output, it never generates it
5. Format / lint

Validation pipeline for every AI-generated query:
1. Parse with `sqlglot` in the target dialect; reject on parse failure
2. Allow `SELECT` only (reject DDL/DML, multiple statements)
3. Verify every table and column exists in the supplied schema
4. Optionally run read-only against a small sample database **in the browser** (DuckDB-WASM or SQLite-WASM) and show results alongside the SQL and any warnings
5. Never connect to a user's real database from the server

Evals:
- 50-100 natural-language questions per sample schema (include the retail schema), each with a gold SQL; measure parse success, schema validity, and **execution result match** against the gold query
- Dialect translation: gold pairs per dialect combination; measure exact/semantic match
- CQL → SQL: unit tests per supported construct

### 7.3 Terminology mapping assistant (`apps/termmap`)

Flow:
1. Upload CSV: local code, description, optional category
2. Choose target system(s). **MVP: ICD-10-CM and LOINC only**
3. **Candidate retrieval** from the xrefcodes dataset: normalize text (expand abbreviations, lowercase, strip noise), then hybrid search: Postgres full-text/trigram plus embeddings (`pgvector`), merged and ranked; keep the top N
4. **LLM rerank and explain:** the model may choose only from the retrieved candidates and returns candidate IDs, a confidence score and a short rationale, or "no match". **Any code not in the candidate list is rejected; every code is verified against the database**
5. **Review UI:** accept / reject / choose another candidate / mark no match; keyboard-friendly; progress tracking
6. **Export:** mapping CSV (and optionally FHIR `ConceptMap` JSON) with status per row

Principles:
- The model never produces a code from memory; the dataset is the source of truth
- Show confidence and always require human confirmation before export
- Upload only code lists and descriptions. Add a notice: no patient data. Auto-delete uploads after a set time
- Only serve code systems whose licenses allow it

Evals:
- Build a gold set from public code descriptions, then generate **noisy local-style descriptions** (abbreviations, reordered words, typos) with known correct targets
- Metrics: top-1 accuracy, top-5 recall, correct "no match" rate
- Compare four setups and publish the table: lexical only, embeddings only, hybrid, hybrid + LLM rerank

### 7.4 dbt Orchestrator (Snowflake-native) (`snowflake/dbt-orchestrator`)

**What it is:** a visual DAG builder plus trigger-and-monitor UI for dbt jobs that run on Snowflake. It lives inside Snowflake (Streamlit in Snowflake and/or a Snowflake Native App), not on the Netcup server.

**Context (verify against current Snowflake docs before building):**
- Snowflake runs deployed dbt projects with the `EXECUTE DBT PROJECT` SQL command, and every orchestration approach (Snowflake tasks, Airflow) uses it
- Tasks that run it must be in the **same database and schema** as the dbt project object, and must use a **user-managed warehouse** (serverless tasks are not supported)
- Snowflake already offers basic scheduling and task graph views, so the tool must add value on top (below), not re-implement a cron

**Differentiators (what makes it worth building):**
1. **Visual DAG editor.** Each node = an `EXECUTE DBT PROJECT` call (command: run / test / build / seed / snapshot; select / exclude; target; vars). Edges = dependencies. Validate: acyclic, valid names, same db/schema rule, warehouse set
2. **Generates real Snowflake objects.** Root task with schedule, child tasks with `AFTER`, optional finalizer task for alerting. Show the generated SQL before deploying (preview / diff), then deploy
3. **Trigger.** Manual "run now", run with parameters (per-run vars), run a single branch
4. **Monitor.** Run history per DAG and per node from Snowflake task history views: status, duration, errors; drill into dbt output for failed nodes
5. **Alerts.** Failure notification via a finalizer task and a notification integration (email first)
6. **Cost visibility.** Credits / runtime per run and per node over time
7. **Drift detection.** Compare the stored DAG definition (YAML in a table or git) against the tasks actually deployed in Snowflake
8. **Governance.** Snowflake RBAC decides who can view, edit, deploy and resume; keep an audit log of changes
9. **Optional AI (via the shared pattern in 7.1):** "explain this failure" from dbt logs, and "suggest a DAG" from the dbt project's manifest. Output validated by the same DAG validator; human approves

**Architecture options:**
- **A (recommended): Streamlit in Snowflake**, with a stored procedure that creates / alters tasks and a metadata schema for DAG definitions and audit. Runs in the user's own account; no credentials leave Snowflake
- **B: Snowflake Native App** packaging of A, for distribution and install-in-one-click. Do this after A works
- **C: Django on Netcup calling Snowflake.** Avoid: it would require storing users' Snowflake credentials

**Public demo (since Snowflake can't be opened to the public):**
- A **browser-only DAG builder on the hub** that uses mock data and outputs the `CREATE TASK ... AFTER` SQL, with a clear "preview only" label
- Screenshots / short video of the real tool running on a personal Snowflake account with a public sample dbt project (e.g. jaffle_shop), plus the GitHub repo and an architecture write-up
- Do not use any company account or data

**Hub page for the tool (Projects section):**
- Problem, who it's for, and a short demo video or GIF
- Architecture diagram: Streamlit in Snowflake, stored procedures, metadata schema, generated tasks
- Screenshots: DAG editor, SQL preview, run history, cost view
- Link to the GitHub repo, the browser-only demo, and a "how I built it" note

**Later: web version (optional, after the Snowflake app works):**
- Stage 1 (no Snowflake access): the browser-only builder, which validates the DAG and outputs SQL to copy and run in Snowflake
- Stage 2 (connected): a web app that talks to Snowflake only through OAuth or key-pair auth with a least-privilege role; never ask for or store passwords. Reuse the same validator and SQL generator package in both apps. Decide this only after the Snowflake-native version is done

**Tests / evals:**
- Unit tests for the DAG validator and the SQL generator (golden-file tests for generated SQL)
- Integration test against a Snowflake test account: deploy a DAG, trigger, read history, drop everything
- Failure cases: cycles, missing warehouse, cross-schema nodes, concurrent runs of the same project (Snowflake recommends `WRITEBACK = FALSE` when branches run the same project at the same time)

## 8. Build order

**Phase 0 — Scaffold (day 1)**
- Create repo, Django project with the layout above, split settings, `.env.example`
- `hub` app with home / about / contact templates and a clean base layout (responsive, dark-mode friendly, fast)
- Host-based middleware and a stub `urls_xref.py`
- Dockerfile, docker-compose, Caddyfile; run locally with Docker

**Phase 1 — Deploy the shell**
- Domains already owned (`ariv24.com`, `xrefcodes.com`): point DNS to the Netcup server once it arrives; provision and harden the server (checklist below)
- Deploy hub + a "coming soon" xrefcodes page with HTTPS
- GitHub Actions auto-deploy, backups, uptime monitor, analytics
- **While waiting for the server:** scaffold and run everything locally in Docker; import xrefcodes locally; build the landing template (Phase 3); build the orchestrator's validator and SQL generator (Phase 4, needs no server); write the server hardening script; prepare DNS records (A records for `ariv24.com`, `xrefcodes.com` and `www`) but do not point them until the server is ready

**Phase 2 — XrefCodes**
- Port existing xrefcodes app into `apps/xrefcodes/` (models, search, value set creator)
- Decide data storage (Postgres tables vs. existing store) and import scripts
- Licensing review of datasets before public launch
- Write the "How I built XrefCodes" note — the main interview asset

**Phase 3 — Landing page + hub content**
- Bento landing page per the design direction above; base layout and shared design tokens
- Projects pages (xrefcodes first), tools index, minimal `notes` app (Markdown posts in admin, tags, RSS, sitemap, Open Graph tags)
  - **Notes app built (2026-11-10):** posts are Markdown files in `content/notes/`, imported by `import_notes` on deploy and editable in the admin; tags, RSS at `/notes/feed/`, `/sitemap.xml`, Open Graph tags, staff previews of drafts. Notes are deep dives for a general audience, neutral and technical, with diagrams rather than code
- About and contact pages

**Phase 4 — dbt Orchestrator (moved up)**
- DAG model + validator + SQL generator with golden-file tests (pure Python, no Snowflake or server needed; can start before the server arrives)
- Streamlit-in-Snowflake UI: DAG editor, preview/deploy, trigger, run history
- Alerts, cost view, drift detection; then optional AI helpers
- Browser-only demo on the hub, screenshots/video, architecture write-up; update its landing tile from "coming soon"

**Phase 5 — AI foundation + Query Lab**
- `ai` app: provider wrapper, schema validation, logging, rate limits, budget cap, eval harness
- CQL → SQL for a documented subset, with tests
- SQL dialect translator (`sqlglot`) and "explain this query"
- Natural language → SQL with the full validation pipeline
- Eval set and a published results write-up

**Phase 6 — Terminology mapping assistant**
- Load xrefcodes ICD-10-CM and LOINC data with embeddings (`pgvector`)
- Hybrid retrieval, LLM rerank restricted to candidates, review UI, CSV / ConceptMap export
- Eval comparison table (lexical vs embeddings vs hybrid vs hybrid + rerank) and a write-up

**Phase 7 — Supporting tools**
- HL7 v2 viewer, FHIR/JSON viewer, NPI lookup, CSV Toolkit, SQL → ER diagram (client-side where possible)
- One tool every few weeks, each with a short write-up

**Phase 8 — Retail app showcase**
- Public demo mode: seeded fake data, demo login, reset button, guided tour
- Later: optional AI layer (vendor invoice ingestion with human review, ask-your-data using the Query Lab validation pipeline)

**Phase 9 — Growth / income (optional)**
- SEO basics per tool (title, description, schema, examples on the page)
- Buy-me-a-coffee link, contact/consulting CTA, newsletter
- xrefcodes: accounts, saved value sets, API keys and rate limits are built (2026-10). It stays invite-only for now (decided 2026-12-24); a paid tier (Stripe or Lemon Squeezy) is on hold

## 9. Conventions (copy into CLAUDE.md)

- Python 3.12, Django 5.x, follow PEP 8; format with `ruff` (lint + format)
- One Django app per tool under `apps/`; keep apps self-contained (own urls, templates, static)
- Settings split into `base/dev/prod`; secrets only via environment variables
- Write tests with `pytest-django` for non-trivial logic (especially converters and parsers)
- Prefer server-rendered templates + HTMX; use vanilla JS for client-side tools; avoid heavy frontend frameworks unless required
- No PHI stored or logged; no analytics that capture user-entered content
- Every public tool page has: purpose, example input, privacy note, link back to hub
- Keep dependencies minimal; pin versions in `requirements/`
- Commit small, meaningful changes; update this plan as decisions are made

## 10. Open questions to settle early

- [ ] How is xrefcodes data stored today (Postgres, SQLite, flat files)? Size of dataset?
- [ ] Which code systems are included, and what are their license terms?
- [ ] Does xrefcodes need user accounts at launch, or is it anonymous first?
- [ ] Netcup plan size (RAM/CPU) for Django + Postgres + Caddy
- [ ] Real name / bio / photo to use on the About page
- [ ] LLM provider, default model and monthly budget cap for the public AI tools
- [ ] Embeddings: which model, and is `pgvector` available in the Postgres image
- [ ] Public AI tools: anonymous with strict limits, bring-your-own-key, or both?
- [ ] dbt Orchestrator: personal Snowflake account for development and demos; Streamlit-in-Snowflake only, or Native App packaging too?
