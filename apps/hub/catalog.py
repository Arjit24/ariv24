"""The hub's apps, in one place: every page that lists them (home, Apps, Projects, About, 404,
the notes) reads them from here.

A new app is one App entry. Its hue (an OKLCH hue angle, 0-360) gives it its colours: each element
that shows the app gets style="--h: N" and hub/site.css works out the tints from that.

Feature text may hold <code>; it is our own copy, so templates mark it safe.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    key: str
    name: str
    blurb: str


@dataclass(frozen=True)
class Shot:
    src: str  # under static/
    width: int
    height: int
    alt: str


@dataclass(frozen=True)
class App:
    key: str  # used as the Projects anchor, so keep it stable
    name: str
    category: str  # a Category key; "" for a part of another app
    href: str
    host: str
    hue: int
    status: str
    icon: str  # the icon partial under templates/hub/
    short: str = ""  # a shorter name, for tight spots like the stack table
    hybrid: bool = False  # the tetherOps icon's Hybrid variant
    shot: Shot | None = None
    line: str = ""  # home list: what it does, in a few words
    data: str = ""  # home list: what happens to your data, in a few words
    desc: str = ""  # Apps page: what it does
    privacy: str = ""  # Apps page: what happens to your data
    lede: str = ""  # Projects page
    features: tuple = ()  # (title, text) pairs
    note: str = ""  # Projects page: "Your data"
    sync: tuple = ()  # (label, text) pairs, shown above the features
    built: tuple = ()  # "Built with": tech keys from TECH, or plain names
    also_uses: tuple = ()  # in the home stack table, though not under "Built with"
    cta: str = ""
    parent: str = ""  # the key of the app this is part of
    caption: str = ""  # under its screenshot on home ("A closer look"); HTML allowed

    @property
    def label(self):
        return self.short or self.name

    @property
    def techs(self):
        return [tech(t) for t in self.built]

    @property
    def parts(self):
        return [a for a in ALL if a.parent == self.key]


# Technologies with a logo in templates/hub/logos/ (Simple Icons, CC0). Anything else is shown
# as its name alone.
TECH = {
    "python": "Python",
    "django": "Django",
    "fastapi": "FastAPI",
    "htmx": "HTMX",
    "javascript": "JavaScript",
    "nodedotjs": "Node.js",
    "postgresql": "PostgreSQL",
    "sqlite": "SQLite",
    "dbt": "dbt",
    "docker": "Docker",
    "caddy": "Caddy",
    "uv": "uv",
}


def tech(key):
    """One stack item: {"logo": key or "", "name": label}."""
    if key in TECH:
        return {"logo": key, "name": TECH[key]}
    return {"logo": "", "name": key}


CATEGORIES = [
    Category("business", "Business", "For healthcare teams and small businesses."),
    Category("data-tools", "Data tools", "For files, data and pipelines."),
    Category("fun", "Fun", "Puzzles and experiments."),
]

ALL = [
    App(
        key="xrefcodes",
        name="XrefCodes",
        category="business",
        href="https://xrefcodes.com",
        host="xrefcodes.com",
        hue=128,
        status="Beta",
        icon="hub/_xref_icon.html",
        shot=Shot(
            "img/shots/xref.jpg",
            1440,
            900,
            "XrefCodes home: from medical codes to SQL in your warehouse",
        ),
        line="Healthcare code sets, turned into warehouse SQL",
        data="No patient data",
        desc="Search healthcare codes, build value sets and cohorts, and generate the SQL for your warehouse.",
        privacy="Never holds patient data. Schemas are uploaded as names and types only.",
        lede="Turns official healthcare code sets into value sets, cohorts and quality measures, then writes the SQL to find those patients in your own data warehouse.",
        features=(
            (
                "Search every code system.",
                "ICD-10-CM, ICD-10-PCS, LOINC, HCPCS, NDC, CVX and more in one search, with the source release beside every result.",
            ),
            (
                "Work with value sets.",
                "Browse 12,000+ VSAC value sets, compare eCQM releases, or build and share your own.",
            ),
            (
                "Describe a cohort in plain rules.",
                "Patients or encounters that have, or don’t have, codes from your lists, with age ranges and measure-style numerators.",
            ),
            (
                "Generate the SQL.",
                "Map your warehouse schema once, then export a dbt project or plain SQL in seven dialects.",
            ),
        ),
        note="Never holds patient data or connects to your database. Schemas are uploaded as names and types only.",
        built=("python", "django", "postgresql", "dbt"),
        also_uses=("docker", "caddy"),
        cta="Visit xrefcodes.com",
    ),
    App(
        key="orvel",
        name="Orvel",
        category="business",
        href="https://orvel.ariv24.com",
        host="orvel.ariv24.com",
        hue=262,
        status="Version 0.5.0",
        icon="hub/_orvel_icon.html",
        shot=Shot(
            "img/shots/orvel.jpg",
            1440,
            900,
            "Orvel home with its dashboard of deals, invoices and stock",
        ),
        line="Runs a small business, from deal to invoice",
        data="Data stays with the business",
        desc="One app for a small business: contacts, CRM, invoices, stock, projects, expenses, appointments, staff and leave. For Mac, Windows or a server.",
        privacy="Your records stay on your computer or in a database you own. Staff private details are encrypted.",
        lede="One installable app to run a small business of 1 to 20 people. Switch on the modules you need: Contacts, CRM, Orders and invoices, Inventory, Projects and time tracking, Expenses, Appointments with online booking, People, Leave and Reports.",
        features=(
            (
                "Everything hands over to the next step.",
                "A won deal becomes a quote, then an order and an invoice; fulfilling it takes the goods out of stock, and billable hours or an appointment go on an invoice in one click.",
            ),
            (
                "The everyday work around it.",
                "Quotes and invoices emailed from your own address, recurring invoices, a daily backup and two-step sign-in.",
            ),
            (
                "A desktop app or a server.",
                "Install it on a Mac or Windows computer and it works offline, or run it with Docker on your own server.",
            ),
            (
                "Team mode.",
                "Several computers share one business through a Postgres database the business owns. Each person signs in to the database as themselves, so it allows them only what Orvel does.",
            ),
        ),
        note="The data stays with the business: on its own computer, or in its own database. Staff private details are encrypted, and only Managers and the person can read them.",
        built=("python", "django", "htmx", "sqlite", "postgresql", "pywebview", "PyInstaller"),
        also_uses=("docker",),
        cta="Download from orvel.ariv24.com",
        caption="<b>Orvel</b> takes a won deal through a quote, an order and an invoice.",
    ),
    App(
        key="ginkgo",
        name="Ginkgo",
        category="data-tools",
        # Ginkgo opens its workspace for anyone who has used a tool there, unless the address names
        # the landing page (#/), so the hub always links to that.
        href="https://ginkgo.ariv24.com/#/",
        host="ginkgo.ariv24.com",
        hue=85,
        status="Live",
        icon="hub/_ginkgo_icon.html",
        shot=Shot(
            "img/shots/ginkgo.jpg",
            2240,
            1282,
            "Ginkgo home: nine areas of tools that run on your device",
        ),
        line="Everyday file and data tools that work offline and with AI agents",
        data="Files are never uploaded",
        desc="A suite of 57 small tools for files and data that run in your browser and chain into flows. Also on the command line, and as an MCP server for AI agents.",
        privacy="Every tool runs on your device. Files are never uploaded, and there is no analytics or tracking.",
        lede="57 everyday tools for files and data that run in your browser: PDF, images, CSV and JSON, SQL, text, design, security and developer tools. Your files are never uploaded, because there is no server to upload them to.",
        features=(
            (
                "Flows.",
                "Chain tools like Unix pipes, typed in a command bar or built by drag and drop, such as <code>data csv-clean | data csv-json</code>. Drop a folder and the flow runs on every file.",
            ),
            (
                "SQL without a database.",
                "Format, lint and translate SQL between dialects, diff two schemas, turn a CSV into inserts or a dbt model, or query a CSV with its own SELECT engine.",
            ),
            (
                "Works offline.",
                "Install it as an app, or save it as a single HTML file. Sessions keep each tool’s options and text, so you pick up where you left off.",
            ),
            (
                "For AI agents and scripts.",
                "The same tools on the command line as <code>kit</code>, and a local MCP server for agents, which runs the work on your machine instead of in the agent’s context.",
            ),
        ),
        note="Every tool runs on your device. No analytics, tracking, cookies or third-party requests, enforced by a strict Content Security Policy.",
        built=("javascript", "nodedotjs", "No npm dependencies"),
        cta="Visit ginkgo.ariv24.com",
        caption="<b>Ginkgo</b> keeps 57 tools in nine areas, all on your device.",
    ),
    App(
        key="tetherops",
        name="tetherOps",
        category="data-tools",
        href="https://tetherops.ariv24.com",
        host="tetherops.ariv24.com",
        hue=150,
        status="Live, invite only",
        icon="hub/_tetherops_icon.html",
        shot=Shot(
            "img/shots/tetherops.jpg",
            1014,
            772,
            "tetherOps replaying a nightly pipeline run up to the model that failed",
        ),
        line="Chains dbt Cloud jobs into pipelines",
        data="Never sees warehouse data",
        desc="Chain dbt Cloud jobs into scheduled pipelines, and re-run only what failed. Use it hosted, or on your own machine with Hybrid.",
        privacy="Stores run metadata, never warehouse data. With Hybrid, your dbt Cloud key, logs and data stay on your machine.",
        lede="An orchestrator for dbt Cloud jobs: it chains them into multi-stage pipelines, runs them on schedule or when their parents finish, and when a model breaks, re-runs only what failed.",
        features=(
            (
                "Stages and joins.",
                "Jobs in a stage run in parallel and the next stage starts when they all succeed; pipelines wait for all or any of their parents.",
            ),
            (
                "Schedules that know what they missed.",
                "Cron with a misfire policy: skip, queue one, or catch up once.",
            ),
            (
                "Smart Retry.",
                "Re-runs the failed models and their children with <code>dbt build --select</code>, then resumes the pipeline.",
            ),
            (
                "Ready for live pipelines.",
                "Alerts, SLAs, auto retry, run insights, an opt-in AI failure explainer, YAML pipelines as code, SSO and an audit log.",
            ),
        ),
        note="Talks only to the dbt Cloud API and stores run metadata, never warehouse data. The API token is never written to disk.",
        built=("python", "fastapi", "SQLModel", "sqlite", "dbt Cloud API"),
        also_uses=("dbt", "docker", "caddy"),
        cta="Visit tetherops.ariv24.com",
        caption="<b>tetherOps</b> replays a nightly run to the model that broke.",
    ),
    App(
        key="hybrid",
        name="tetherOps Hybrid",
        short="Hybrid",
        category="",
        parent="tetherops",
        href="https://hybrid.tetherops.ariv24.com",
        host="hybrid.tetherops.ariv24.com",
        hue=150,
        status="Beta",
        icon="hub/_tetherops_icon.html",
        hybrid=True,
        lede="tetherOps in two parts: an app on your own computer or server runs the pipelines and keeps your dbt Cloud key, and a website where your whole team follows every run.",
        sync=(
            (
                "Sent to the website every 30 seconds",
                "Pipeline names, statuses, timings and error summaries",
            ),
            ("Never leaves your machine", "Your dbt Cloud token, logs and warehouse data"),
        ),
        features=(
            (
                "Only outbound.",
                "The app opens every connection, so you open no ports. Every 30 seconds it sends pipeline names, statuses, timings and error summaries.",
            ),
            (
                "A dashboard for the team.",
                "What’s running now, failures in the last 24 hours, 7-day success rates and p50/p95 durations per pipeline.",
            ),
            (
                "Pause and retry from the website.",
                "Operators can pause a schedule or retry a failed run; the app picks it up within seconds.",
            ),
            (
                "Keeps running on its own.",
                "Schedules never depend on the website. Workspaces, roles and sign-in live there; install is one line per workspace.",
            ),
        ),
        built=("python", "fastapi", "SQLModel", "postgresql", "uv"),
        also_uses=("caddy",),
        cta="Visit Hybrid",
    ),
    App(
        key="sudoku",
        name="Sudoku Solver",
        category="fun",
        href="https://sudoku.ariv24.com",
        host="sudoku.ariv24.com",
        hue=30,
        status="Live",
        icon="hub/_sudoku_icon.html",
        shot=Shot("img/shots/sudoku.jpg", 1440, 900, "Sudoku Solver with Arto Inkala’s puzzle"),
        line="Solves any sudoku five different ways",
        data="Puzzles stay in your browser",
        desc="Solve any sudoku five ways, from brute force to Dancing Links, and read how each method works.",
        privacy="Runs entirely in your browser. Puzzles are never sent anywhere.",
        lede="Solves any sudoku five different ways, from brute force to Donald Knuth’s Dancing Links, and shows how each method works and what it costs.",
        features=(
            (
                "Five methods, side by side.",
                "Brute force, smart guessing, logic plus guessing, Dancing Links and logic only. Compare all runs every method on the same puzzle.",
            ),
            (
                "Watch the search.",
                "Each solve replays square by square, with the number of guesses it needed.",
            ),
            (
                "How each one works.",
                "Plain steps, an everyday analogy and its Big-O, plus averages over 24 test puzzles.",
            ),
            (
                "Puzzles to try.",
                "Generate a new puzzle at any level, or load famous ones such as Arto Inkala’s “world’s hardest”.",
            ),
        ),
        note="Runs entirely in your browser. Puzzles are never sent anywhere.",
        built=("HTML", "CSS", "javascript", "One page"),
        cta="Visit sudoku.ariv24.com",
    ),
]

BY_KEY = {a.key: a for a in ALL}
# The apps a visitor opens, in the order every page lists them. Parts (Hybrid) show inside their app.
APPS = [a for a in ALL if not a.parent]

# ariv24.com itself, for notes about this site: the brand mark, no hue.
SITE = App(
    key="site",
    name="Ariv24",
    category="",
    href="/",
    host="ariv24.com",
    hue=0,
    status="",
    icon="hub/_site_icon.html",
)

# Which app a note is about: the Note.site text, lowercased. Notes with no match stay neutral.
NOTE_SITES = {
    "xrefcodes": BY_KEY["xrefcodes"],
    "orvel": BY_KEY["orvel"],
    "ginkgo": BY_KEY["ginkgo"],
    "tetherops": BY_KEY["tetherops"],
    "tetherops hybrid": BY_KEY["hybrid"],
    "sudoku solver": BY_KEY["sudoku"],
    "ariv24.com": SITE,
    "ariv24": SITE,
}

# The order of the home page's "What they're built with" table.
STACK_ORDER = [
    "python",
    "django",
    "fastapi",
    "htmx",
    "javascript",
    "postgresql",
    "sqlite",
    "dbt",
    "docker",
    "caddy",
]


# About, "What I work on": (title, text, app keys); each leads to the first app's write-up.
ABOUT_WORK = [
    (
        "Healthcare data",
        "Turning official code sets into value sets, cohorts and the SQL that finds those patients in a warehouse.",
        ["xrefcodes"],
    ),
    (
        "Data pipelines and files",
        "Keeping dbt Cloud jobs running in order, and small tools for files and data that never leave your device.",
        ["tetherops", "ginkgo"],
    ),
    (
        "Running a small business",
        "One app for contacts, invoices, stock, staff and leave, with the records kept by the business.",
        ["orvel"],
    ),
]
# About, "How this site runs": (label, tech keys, text)
SITE_STACK = [
    (
        "Code",
        ["python", "django", "htmx"],
        "Python 3.12 and Django 5.2, with HTMX where a page needs it.",
    ),
    ("Data", ["postgresql"], "PostgreSQL 16, backed up every night to another place."),
    ("Serving", ["caddy"], "gunicorn and WhiteNoise, behind Caddy for HTTPS."),
    (
        "Hosting",
        ["docker"],
        "Docker Compose on one rented server with 4 vCPUs and 8 GB of memory.",
    ),
]


def app_for_note(note):
    return NOTE_SITES.get(note.site.strip().lower()) if note.site else None


def categories():
    """Each category with its apps, for the pages that group them."""
    return [{"category": c, "apps": [a for a in APPS if a.category == c.key]} for c in CATEGORIES]


def stack():
    """[{"tech": {...}, "apps": [App, ...]}] for the home page, from each app's stack."""
    rows = []
    for key in STACK_ORDER:
        users = [a for a in ALL if key in a.built or key in a.also_uses]
        if users:
            rows.append({"tech": tech(key), "apps": users})
    return rows
