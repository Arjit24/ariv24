"""The hub's apps, in one place: every page that lists them (home, Projects, About, 404, the notes)
reads them from here.

A new app is one App entry. Its hue (an OKLCH hue angle, 0-360) gives it its colours: each element
that shows the app gets style="--h: N" and hub/site.css works out the tints from that.

Feature and case-study text may hold <b> and <code>; it is our own copy, so templates mark it safe.
Case studies state real numbers only, taken from the apps, their repos and their notes.
"""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Category:
    key: str
    name: str
    blurb: str


@dataclass(frozen=True)
class Shot:
    """A whole app screen. src is the source JPEG under static/; scripts/make_shots.py makes the AVIF,
    WebP and JPEG copies the pages serve (<stem>-720, <stem>-<full>) and the phone crop (<stem>-phone)."""

    src: str  # under static/
    width: int
    height: int
    alt: str
    phone: tuple = ()  # (width, height) of the readable crop shown on phones; () for none

    @property
    def stem(self):
        return self.src.rsplit(".", 1)[0]

    @property
    def widths(self):
        return (720, min(1440, self.width))

    def file(self, width, ext):
        return f"{self.stem}-{width}.{ext}"

    @property
    def preview(self):
        """Layout A's preview swaps a plain <img>, so it gets the full-width WebP."""
        return self.file(self.widths[-1], "webp")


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
    short: str = ""  # a shorter name, for tight spots; never one that hides which app it is
    hybrid: bool = False  # the tetherOps icon's Hybrid variant
    shot: Shot | None = None
    line: str = ""  # home list: what it does, in a few words
    data: str = ""  # home list: what happens to your data, in a few words
    desc: str = ""  # Projects: what it does, under its name
    note: str = ""  # Projects: "Your data"
    built: tuple = ()  # "Built with": tech keys from TECH, or plain names
    also_uses: tuple = ()  # in the home stack table, though not under "Built with"
    cta: str = ""
    parent: str = ""  # the key of the app this is part of
    caption: str = ""  # under its screenshot on home ("A closer look"); HTML allowed
    # Projects case study; HTML allowed. A part (Hybrid) leaves out problem's heading and shows it as its lede.
    problem: str = ""
    decisions: tuple = ()  # each "<b>The decision</b> and why"
    result: tuple = ()  # where it stands, real numbers only
    next: str = ""
    finished: bool = False  # nothing planned, so it stays off the Now page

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
            phone=(840, 560),
        ),
        line="Healthcare code sets, turned into warehouse SQL",
        data="No patient data",
        desc="Search healthcare codes, build value sets and cohorts, and generate the SQL for your warehouse.",
        note="Never holds patient data or connects to your database. Schemas are uploaded as names and types only.",
        built=("python", "django", "postgresql", "dbt"),
        also_uses=("docker", "caddy"),
        cta="Visit xrefcodes.com",
        problem="Healthcare analytics starts with finding the right codes. A web search tends to turn up a few codes rather than the full set, often from an outdated release, and ICD-10-CM changes every year.",
        decisions=(
            "<b>Every code tied to its source and release</b>, shown beside every result.",
            "<b>No patient data, by construction:</b> schemas in, SQL out.",
            "<b>Boring infrastructure:</b> one Django app and one Postgres database; search stays in Postgres.",
        ),
        result=(
            "One search across ICD-10-CM, ICD-10-PCS, LOINC, HCPCS, NDC, CVX and more.",
            "12,000+ VSAC value sets; SQL in seven dialects or as a dbt project.",
            "Accounts, saved value sets, and an API with named keys you can revoke.",
            "About 600 automated tests. In private beta.",
        ),
        next="Opening it up beyond invited users. It stays invite-only for now.",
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
            phone=(605, 325),
        ),
        line="Runs a small business, from deal to invoice",
        data="Data stays with the business",
        desc="One app for a small business: contacts, CRM, invoices, stock, projects, expenses, appointments, staff and leave. For Mac, Windows or a server.",
        note="The data stays with the business: on its own computer, or in its own database. Staff private details are encrypted, and only Managers and the person can read them.",
        built=("python", "django", "htmx", "sqlite", "postgresql", "pywebview", "PyInstaller"),
        also_uses=("docker",),
        cta="Download from orvel.ariv24.com",
        caption="<b>Orvel</b> takes a won deal through a quote, an order and an invoice.",
        problem="A business of 1 to 20 people keeps its deals, invoices, stock and staff in separate places (the first pilot ran on paper, Excel and Tally), so nothing hands over to the next step.",
        decisions=(
            "<b>Modules you switch on</b>, each declaring what it depends on.",
            "<b>A desktop app first:</b> Django in a native window that works offline, or Docker on a server.",
            "<b>Team mode on a database the business owns,</b> with one database login per person so Postgres enforces the permissions.",
        ),
        result=(
            "Version 0.5.0 for Mac, Windows and servers.",
            "Free and open source (AGPL-3.0), with the code on request.",
            "Ten modules, from Contacts and CRM to Leave and Reports, plus an India GST plugin and encrypted cloud backups.",
            "Staff private details encrypted; only Managers and the person can read them.",
        ),
        next="Code signing, so Mac and Windows stop warning about the app, then team mode on phones.",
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
            "Ginkgo home: private file flows for you and your AI",
            phone=(1100, 760),
        ),
        line="Private file flows for you and your AI",
        data="Files are never uploaded",
        desc="Small tools for PDFs, images, spreadsheets, SQL and text that run in your browser. Put them in a row to make a flow, then run it on one file or a whole folder. Also on the command line, and as an MCP server for AI agents.",
        note="Every tool runs on your device. No analytics, tracking, cookies or third-party requests, enforced by a strict Content Security Policy.",
        built=("javascript", "nodedotjs", "No npm dependencies"),
        cta="Visit ginkgo.ariv24.com",
        caption="<b>Ginkgo</b> cleans, converts and combines files, all on your device.",
        problem="Merging a PDF or cleaning a spreadsheet usually means uploading it to someone else’s server, and AI agents burn their context doing the same work in text.",
        decisions=(
            "<b>No server to upload to:</b> every tool runs on the device, behind a strict Content Security Policy.",
            "<b>No npm dependencies</b>, so it builds to one HTML file that works offline.",
            "<b>Tools chain like Unix pipes,</b> and the same tools run as the <code>kit</code> CLI and a local MCP server.",
        ),
        result=(
            "Works with PDFs, images, Excel, CSV and JSON, SQL, text and more.",
            "Flows are built in plain words, checked on one file, then run on all of them.",
            "No analytics, tracking, cookies or third-party requests.",
        ),
        next="Reading text in scans (OCR), then ZIP files and grabbing frames from video.",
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
            phone=(720, 340),
        ),
        line="Chains dbt Cloud jobs into pipelines",
        data="Never sees warehouse data",
        desc="Chain dbt Cloud jobs into scheduled pipelines, and re-run only what failed. Use it hosted, or on your own machine with Hybrid.",
        note="Talks only to the dbt Cloud API and stores run metadata, never warehouse data. The API token is never written to disk.",
        built=("python", "fastapi", "SQLModel", "sqlite", "dbt Cloud API"),
        also_uses=("dbt", "docker", "caddy"),
        cta="Visit tetherops.ariv24.com",
        caption="<b>tetherOps</b> replays a nightly run to the model that broke.",
        problem="dbt projects build on each other across teams, and the data is only right if their dbt Cloud jobs refresh in order, after the jobs they read from.",
        decisions=(
            "<b>Orchestrate, don’t rebuild:</b> it chains jobs that already exist in dbt Cloud.",
            "<b>Read <code>run_results.json</code>, not the logs,</b> and let dbt work out what is downstream.",
            "<b>Store as little as possible:</b> run metadata only; the API token is never written to disk.",
        ),
        result=(
            "Stages, joins, cron with a misfire policy, and Smart Retry of only the failed models.",
            "About 140 automated tests on the ordering logic.",
            "Live, by invitation.",
        ),
        next="Running dbt Core projects with the same Smart Retry.",
    ),
    App(
        key="hybrid",
        name="tetherOps Hybrid",
        category="",
        parent="tetherops",
        href="https://hybrid.tetherops.ariv24.com",
        host="hybrid.tetherops.ariv24.com",
        hue=150,
        status="Beta",
        icon="hub/_tetherops_icon.html",
        hybrid=True,
        note="Your dbt Cloud token, logs and warehouse data never leave your machine. The website gets pipeline names, statuses, timings and error summaries.",
        built=("python", "fastapi", "SQLModel", "postgresql", "uv"),
        also_uses=("caddy",),
        cta="Visit Hybrid",
        problem="Some teams can’t hand their dbt Cloud key to a hosted service. Hybrid splits tetherOps in two: an app on your own machine runs the pipelines and keeps the key, and a website shows the whole team every run.",
        decisions=(
            "<b>Only outbound:</b> the app opens every connection, so you open no ports.",
            "<b>Schedules never depend on the website;</b> pause and retry from it apply within seconds.",
        ),
        result=("In beta. Sends names, statuses, timings and error summaries every 30 seconds.",),
        next="Signed native installers and a menu-bar icon.",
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
        shot=Shot(
            "img/shots/sudoku.jpg",
            1440,
            900,
            "Sudoku Solver with Arto Inkala’s puzzle",
            phone=(485, 320),
        ),
        line="Solves any sudoku five different ways",
        data="Puzzles stay in your browser",
        desc="Solve any sudoku five ways, from brute force to Dancing Links, and read how each method works.",
        note="Runs entirely in your browser. Puzzles are never sent anywhere.",
        built=("HTML", "CSS", "javascript", "One page"),
        cta="Visit sudoku.ariv24.com",
        problem="Sudoku methods are usually explained in the abstract. It’s hard to see what each one actually costs on a real puzzle.",
        decisions=(
            "<b>Every method on the same puzzle,</b> counted in guesses.",
            "<b>Replay the search</b> square by square.",
            "<b>One page in the browser;</b> puzzles are never sent anywhere.",
        ),
        result=(
            "On Arto Inkala’s puzzle: brute force 49,558 guesses, smart guessing 1,850, logic plus guessing and Dancing Links 172 each.",
            "Averages over 24 test puzzles.",
        ),
        next="Nothing planned; it’s finished as a demo.",
        finished=True,
    ),
    App(
        key="chess",
        name="Smart Move Chess",
        category="fun",
        href="https://chess.ariv24.com",
        host="chess.ariv24.com",
        hue=215,
        status="Live",
        icon="hub/_chess_icon.html",
        shot=Shot(
            "img/shots/chess.jpg",
            1440,
            900,
            "Smart Move Chess showing the best move, a knight sacrifice on f7, and why it works",
            phone=(644, 386),
        ),
        line="Finds the best chess move and explains why",
        data="Games stay in your browser",
        desc="Find the best move and learn why it works. With endless puzzles, chess notation lessons and memory drills, 32 opening and tactics lessons, and game review.",
        note="Runs entirely in your browser. Games, positions and pictures are never sent anywhere.",
        built=("HTML", "CSS", "javascript", "Stockfish"),
        cta="Visit chess.ariv24.com",
        problem="A chess engine answers with a score and a line of notation. That tells you what to play, but not why it works, so there’s little to learn from it.",
        decisions=(
            "<b>Reasons checked on the board,</b> not guessed: a fork, a piece left undefended, a passed pawn.",
            "<b>The engine runs on your device:</b> Stockfish works in the browser, so there’s no server to send a game to.",
            "<b>Puzzles that don’t run out:</b> Stockfish plays itself on your device, and a position is kept only when one answer is clearly best.",
        ),
        result=(
            "Best move, puzzles, lessons, game review, and a board scan that reads a screenshot.",
            "32 opening and tactics lessons, an eight-step notation course and five drills.",
            "Works offline after the first visit.",
        ),
        next="Nothing planned for now.",
        finished=True,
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
    "smart move chess": BY_KEY["chess"],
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
        "Turning official code sets into value sets and the SQL that finds those patients, in seven SQL dialects or as a dbt project.",
        ["xrefcodes"],
    ),
    (
        "Data pipelines",
        "Chaining dbt Cloud jobs so they refresh in order and, when one breaks, re-running only what failed.",
        ["tetherops"],
    ),
    (
        "Offline file tools",
        "Tools for files and data that work without a server, with no npm dependencies, so they build to one HTML file.",
        ["ginkgo"],
    ),
    (
        "Business apps",
        "One app for contacts, invoices, stock, staff and leave, where each business owns its database.",
        ["orvel"],
    ),
]


# The Now page. "Lately" holds only what has shipped, and "Next" comes from each app's own next line,
# so it always matches Projects. Change NOW_UPDATED whenever the copy here or a next line changes.
NOW_UPDATED = date(2026, 12, 24)
NOW_LATELY = [
    (
        "Orvel 0.5.0",
        "Released on 7 December, with a dashboard in sections, a deals funnel, a dark theme and the business’s own logo.",
    ),
    (
        "Ginkgo went live",
        "In mid-December: 57 tools for files and data that work offline, at ginkgo.ariv24.com.",
    ),
    (
        "This site",
        "Projects became case studies, and there are new notes on Orvel, Ginkgo, Sudoku Solver and how it’s all hosted.",
    ),
]
NOW_IDEAS = [
    (
        "HL7 v2 message viewer",
        "Reads a message in the browser, so patient data never leaves the device.",
    ),
    ("FHIR viewer", "Checks FHIR JSON and shows each resource in a form you can read."),
    ("NPI lookup", "Finds US healthcare providers in the free public registry."),
    (
        "SQL to ER diagram",
        "Draws the tables and how they join, from the <code>CREATE TABLE</code> statements.",
    ),
]


def coming_next():
    """Every app and part with something planned, for the Now page."""
    return [a for a in ALL if a.next and not a.finished]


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
