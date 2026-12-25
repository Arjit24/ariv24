---
title: One small server, several apps: hosting Django with Docker and Caddy
summary: How this site, XrefCodes and tetherOps share one virtual server, deploy on every push, and keep backups that have actually been restored.
site: ariv24.com
tags: Django, Self-hosting
status: published
published: 2026-12-18
position: 5
---
This site, XrefCodes, tetherOps and the website half of tetherOps Hybrid all run on one rented virtual server. It has four virtual CPUs, 8 GB of memory and a 160 GB disk.

This note explains how that works: how one server serves several domains safely, the rules each app follows so they never get in each other's way, how a push to GitHub becomes a deploy, and how the databases are backed up somewhere else every night.

## Why one small server

### The trade-off

A managed platform takes care of servers, certificates and scaling, and charges per app and per database for it. For a handful of small apps that each see modest traffic, those charges add up quickly, and much of what they pay for is capacity that is never used.

One server reverses the trade. It is cheap and predictable, everything is in one place, and nothing is hidden behind a dashboard. In return, it is one person's job to keep it updated, backed up and running, and if the machine fails, everything on it is down until it is rebuilt.

That trade only works if running the server is boring. So the setup is built around a few deliberate choices:

- **Plain, well-known tools.** Docker Compose for each app, Caddy as the web server, Postgres for data, GitHub Actions for deploys. Nothing that needs a specialist.
- **Apps that cannot affect each other.** Each app has its own containers, its own database and its own secrets.
- **A written contract.** One document describes the rules every app on the server follows, so adding an app, or moving everything to a new server, is a checklist rather than an investigation.
- **Backups that are tested, not assumed.**

## One front door for every app

Only one program on the server is reachable from the internet: **Caddy**, a web server that obtains and renews HTTPS certificates automatically. Every domain points at the same server, and Caddy decides which app each request belongs to.

<figure class="diagram animate">
<svg viewBox="0 0 480 316" style="max-width:480px" role="img" aria-label="Visitors connect over HTTPS to Caddy, the only public entry point. Caddy routes each domain to its app, and each app reaches its own database on a private network.">
  <defs><marker id="arrow-h1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <g class="step" style="--step:0">
    <rect class="box" x="90" y="0" width="300" height="52" rx="10"/>
    <text class="label" x="240" y="22" text-anchor="middle">Visitors</text>
    <text class="label mono" x="240" y="40" text-anchor="middle">every domain, over HTTPS</text>
  </g>
  <g class="step" style="--step:1">
    <path class="edge" d="M240 52V78" marker-end="url(#arrow-h1)"/>
  </g>
  <g class="step" style="--step:2">
    <rect class="box accent" x="60" y="80" width="360" height="52" rx="10"/>
    <text class="label" x="240" y="102" text-anchor="middle">Caddy, the only public entry</text>
    <text class="label mono" x="240" y="120" text-anchor="middle">certificates · routes by domain</text>
  </g>
  <g class="step" style="--step:3">
    <path class="edge" d="M160 132 74 170" marker-end="url(#arrow-h1)"/>
    <path class="edge" d="M240 132V170" marker-end="url(#arrow-h1)"/>
    <path class="edge" d="M320 132 406 170" marker-end="url(#arrow-h1)"/>
  </g>
  <g class="step" style="--step:4">
    <rect class="box" x="0" y="172" width="148" height="52" rx="10"/>
    <text class="label" x="74" y="194" text-anchor="middle">xrefcodes.com</text>
    <text class="label mono" x="74" y="212" text-anchor="middle">Django app</text>
    <rect class="box" x="166" y="172" width="148" height="52" rx="10"/>
    <text class="label" x="240" y="194" text-anchor="middle">ariv24.com</text>
    <text class="label mono" x="240" y="212" text-anchor="middle">Django app</text>
    <rect class="box" x="332" y="172" width="148" height="52" rx="10"/>
    <text class="label" x="406" y="194" text-anchor="middle">tetherOps</text>
    <text class="label mono" x="406" y="212" text-anchor="middle">FastAPI apps</text>
  </g>
  <g class="step" style="--step:5">
    <path class="edge" d="M74 224V262" marker-end="url(#arrow-h1)"/>
    <path class="edge" d="M240 224V262" marker-end="url(#arrow-h1)"/>
    <path class="edge" d="M406 224V262" marker-end="url(#arrow-h1)"/>
  </g>
  <g class="step" style="--step:6">
    <rect class="box ghost" x="0" y="264" width="148" height="52" rx="10"/>
    <text class="label" x="74" y="286" text-anchor="middle">Its own database</text>
    <text class="label mono" x="74" y="304" text-anchor="middle">not shared</text>
    <rect class="box ghost" x="166" y="264" width="148" height="52" rx="10"/>
    <text class="label" x="240" y="286" text-anchor="middle">Its own database</text>
    <text class="label mono" x="240" y="304" text-anchor="middle">not shared</text>
    <rect class="box ghost" x="332" y="264" width="148" height="52" rx="10"/>
    <text class="label" x="406" y="286" text-anchor="middle">Its own databases</text>
    <text class="label mono" x="406" y="304" text-anchor="middle">not shared</text>
  </g>
</svg>
<figcaption>Only Caddy faces the internet. Each app keeps its own database, reachable from that app alone.</figcaption>
</figure>

### How requests find their app

Caddy itself runs in a container, and it shares one private Docker network with each Docker app's web container, which joins it under a fixed name. A request for `ariv24.com` arrives at Caddy, which passes it to the container named for this site. The tetherOps apps run as ordinary system services rather than containers, and listen only on addresses inside the server, where the same front door forwards to them. Either way, no app opens a port to the outside world.

Adding an app is two small steps on top of starting its containers: a DNS record pointing its domain at the server, and a few lines in Caddy's configuration naming the domain and the container. Caddy fetches the certificate on its own the first time someone visits.

### A detail that shaped the rules

Docker makes a container reachable from outside by writing its own network rules, and those rules take effect before the server's usual firewall sees the traffic. A container that publishes a port can therefore be open to the internet even when the firewall says it is closed. The simplest defence is a rule: **no app publishes a port**, apart from a database bound to the server's own loopback address so that backups can reach it. Everything public goes through Caddy.

### DNS today, a proxy when it's needed

The domains' DNS is managed at Cloudflare, with Cloudflare's proxy switched off for now: visitors connect straight to the server, and Caddy obtains its certificates directly.

Switching the proxy on would add protection against floods of traffic and hide the server's address, so the setup is ready for it. Three things had to be right first:

- **The visitor's real address.** Behind a proxy, every request seems to come from the proxy. The apps' rate limits, such as the one on the contact form, need the visitor's own address. Caddy now trusts the header that carries it only when the request really comes from Cloudflare, and hands each app exactly one address, so a visitor cannot forge it.
- **Certificate renewals.** Caddy renews its certificates over plain HTTP, so the proxy must not force every request to HTTPS on its own. Caddy redirects to HTTPS itself.
- **All or nothing.** The domains share one address. Hiding it only works if every one of them goes through the proxy, and the firewall then lets only Cloudflare reach the web ports. Because of the Docker detail above, that firewall rule has to be written where Docker's own rules are, not only in the usual firewall.

## The rules every app follows

The server has a short written contract for its Docker apps, XrefCodes and this site. Every app built that way, whoever builds it, follows the same rules:

| Rule | Why |
| --- | --- |
| Each app lives in its own folder, as its own Docker Compose project | Names, volumes and networks never collide, and moving servers means copying folders |
| Each app runs its own database container; nothing is shared | Upgrading or restoring one app cannot touch another |
| Only an app's web container joins the network Caddy uses | Databases stay unreachable from anywhere else |
| No published ports, except a database on the loopback address | Only Caddy faces the internet |
| Secrets live in an environment file on the server, never in git, with a copy in a password manager | Rebuilding on a new server needs them, and the repository can be shared safely |
| Logs are kept for 14 days at most | The privacy policies promise it |
| Every database is dumped, encrypted and copied off the server each night | The server can fail |

The two tetherOps apps are much smaller and run as system services instead, each with its own database and its own daily backup job. They follow the parts that matter most: nothing public except through Caddy, nothing shared with another app, and secrets kept out of git.

Some setup belongs to the server rather than to any app, and it was done once:

- **Sign-in with keys only**, no passwords and no direct administrator login.
- **A firewall** that allows only web traffic and remote administration.
- **Automatic security updates** for the operating system.
- **Swap space**, so that a large data load in XrefCodes cannot run the machine out of memory.

### Moving to another server

Because every app is a folder, a Compose project and a database dump, moving is a checklist: prepare the new server the same way, copy each app's folder, restore each database from its latest dump, start the containers, copy Caddy's configuration, and switch the DNS records. Keeping the records' time-to-live short makes the switch take minutes, and the old server stays up for a day or two as a fallback.

## From a push to a live site

Every push to the main branch of this site's repository is tested and, if the tests pass, deployed. There is no manual step.

<figure class="diagram animate">
<svg viewBox="0 0 360 372" style="max-width:360px" role="img" aria-label="A push to the main branch runs the tests. If they pass, GitHub Actions connects to the server, pulls and rebuilds the app, runs migrations, updates the notes, and checks the health endpoint.">
  <defs><marker id="arrow-h2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <g class="step" style="--step:0">
    <rect class="box" x="40" y="0" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="22" text-anchor="middle">Push to main</text>
    <text class="label mono" x="180" y="40" text-anchor="middle">GitHub</text>
  </g>
  <g class="step" style="--step:1">
    <path class="edge" d="M180 52V78" marker-end="url(#arrow-h2)"/>
  </g>
  <g class="step" style="--step:2">
    <rect class="box" x="40" y="80" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="102" text-anchor="middle">Tests</text>
    <text class="label mono" x="180" y="120" text-anchor="middle">lint · migrations · test suite</text>
  </g>
  <g class="step" style="--step:3">
    <path class="edge" d="M180 132V158" marker-end="url(#arrow-h2)"/>
  </g>
  <g class="step" style="--step:4">
    <rect class="box accent" x="40" y="160" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="182" text-anchor="middle">Deploy</text>
    <text class="label mono" x="180" y="200" text-anchor="middle">pull · rebuild · migrate</text>
  </g>
  <g class="step" style="--step:5">
    <path class="edge" d="M180 212V238" marker-end="url(#arrow-h2)"/>
  </g>
  <g class="step" style="--step:6">
    <rect class="box" x="40" y="240" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="262" text-anchor="middle">Update the notes</text>
    <text class="label mono" x="180" y="280" text-anchor="middle">from Markdown in the repository</text>
  </g>
  <g class="step" style="--step:7">
    <path class="edge" d="M180 292V318" marker-end="url(#arrow-h2)"/>
  </g>
  <g class="step" style="--step:8">
    <rect class="box ok" x="40" y="320" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="342" text-anchor="middle">Health check</text>
    <text class="label mono" x="180" y="360" text-anchor="middle">the site must answer "ok"</text>
  </g>
</svg>
<figcaption>The deploy only starts if every check before it has passed.</figcaption>
</figure>

### The checks

The tests run in GitHub Actions against a real Postgres database, the same version as production:

- **Lint and formatting,** so style problems never reach a review.
- **A migrations check,** which fails if a model changed without a matching database migration.
- **The test suite,** including the notes app, the contact form and the routing between domains.

### The deploy

If the checks pass, the workflow connects to the server over SSH with a key used only for deploys. On the server it pulls the new code, rebuilds the app's container, applies database migrations, loads the notes from the Markdown files in the repository, and cleans up old images. Finally, from outside the server, it calls the site's health endpoint, which only answers "ok" once the app is running and its database responds. If it does not answer within about half a minute, the run fails and the failure is visible in GitHub.

A few details keep this predictable:

- **One deploy at a time.** Deploys wait in line; if several pushes arrive together, a waiting deploy is replaced by the newest one, so the server only ever moves forward.
- **The image carries the app.** Static files are collected and given content-based names when the image is built, and served by the app itself. A new stylesheet gets a new file name, so no visitor ever sees a stale copy.
- **Settings come from the environment.** The same code runs in development, in CI and in production; only the environment file differs.
- **Short interruptions.** Rebuilding the container means the site is unavailable for a few seconds during a deploy. For a portfolio, that is an acceptable price for simplicity.

## Backups, and proving they restore

A backup that has never been restored is a hope, not a backup. So backups here come with a restore script, and the restore is tested, not assumed.

<figure class="diagram animate">
<svg viewBox="0 0 360 372" style="max-width:360px" role="img" aria-label="Every night a scheduled job dumps the database, checks the dump, encrypts it, copies it to object storage with another provider, and keeps a rolling history of daily, weekly and monthly copies.">
  <defs><marker id="arrow-h3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <g class="step" style="--step:0">
    <rect class="box" x="40" y="0" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="22" text-anchor="middle">Every night</text>
    <text class="label mono" x="180" y="40" text-anchor="middle">a scheduled job on the server</text>
  </g>
  <g class="step" style="--step:1">
    <path class="edge" d="M180 52V78" marker-end="url(#arrow-h3)"/>
  </g>
  <g class="step" style="--step:2">
    <rect class="box" x="40" y="80" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="102" text-anchor="middle">Dump the database</text>
    <text class="label mono" x="180" y="120" text-anchor="middle">every table, in one file</text>
  </g>
  <g class="step" style="--step:3">
    <path class="edge" d="M180 132V158" marker-end="url(#arrow-h3)"/>
  </g>
  <g class="step" style="--step:4">
    <rect class="box accent" x="40" y="160" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="182" text-anchor="middle">Encrypt it</text>
    <text class="label mono" x="180" y="200" text-anchor="middle">the key is also kept off the server</text>
  </g>
  <g class="step" style="--step:5">
    <path class="edge" d="M180 212V238" marker-end="url(#arrow-h3)"/>
  </g>
  <g class="step" style="--step:6">
    <rect class="box" x="40" y="240" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="262" text-anchor="middle">Copy it off-site</text>
    <text class="label mono" x="180" y="280" text-anchor="middle">object storage, another provider</text>
  </g>
  <g class="step" style="--step:7">
    <path class="edge" d="M180 292V318" marker-end="url(#arrow-h3)"/>
  </g>
  <g class="step" style="--step:8">
    <rect class="box ok" x="40" y="320" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="342" text-anchor="middle">Keep a rolling history</text>
    <text class="label mono" x="180" y="360" text-anchor="middle">daily · weekly · monthly</text>
  </g>
</svg>
<figcaption>The backups leave the server and the provider that runs it, so neither failing loses the data.</figcaption>
</figure>

### How it works

For XrefCodes and this site, a scheduled job takes a full dump of the database each night, encrypts it, and uploads it to object storage at a different company from the server provider. The two apps were set up at different times and use different tools for the same idea:

| | XrefCodes | This site |
| --- | --- | --- |
| Dump | On the server, then checked that it reads back | Inside the database's own container, streamed straight out |
| Encrypt and copy | Encrypted file, then copied off-site | A backup tool that encrypts, copies and removes duplicate data in one step |
| History kept | 14 daily, 8 weekly, 12 monthly | 7 daily, 4 weekly, 6 monthly |

The second way is simpler: there is no file left on the server, and because the dump runs inside the database's container, the dump tool always matches the database's version. That turned out to matter (below).

The encryption key is stored on the server, so the job can run unattended, and also in a password manager off the server. Without the key, the backups are unreadable, which is exactly the point if the storage is ever exposed, and exactly the risk if the key is ever lost.

The tetherOps apps keep their own nightly copies, 14 days of them, with the same rule as everything else: one app's backup never touches another app's data.

### Proving the restore

Each of these apps has a restore script: download a backup, decrypt it, and load it into a database. XrefCodes' restore test goes one step further and never touches the live database: it rebuilds the backup in a throwaway database, checks that the core tables have rows, then drops it. On a development copy, the encrypted dump was 62 MB and took about 9 seconds; the restore test rebuilt it in about 26. The first backup on the server was 82 MB, and the restore test passed on it.

Setting the backups up properly turned up three problems that are easy to miss:

- **Tool versions matter.** The operating system's own copy of Postgres's dump tool was newer than the database, and its dumps refused to load back into that older database. A backup that cannot be restored is worse than none, because it looks fine. The XrefCodes job now uses the dump tool that matches the database version; this site avoids the question by dumping from inside the database's container.
- **Packaged tools can be too old, too.** The copying tool from the operating system's packages was old enough that the storage service refused every upload. A current release from the tool's own site fixed it.
- **Storage settings can quietly break a backup.** Some object storage offers rules that automatically delete or archive old files. Backup tools that manage their own history need to read and rewrite those files, so such rules would corrupt the backup over time. The bucket keeps only a rule that cleans up abandoned uploads.

## What this site itself runs on

This site is the simplest app on the server, and a fair picture of the rest:

| Part | What it uses |
| --- | --- |
| Code | Python 3.12 and Django 5.2, with pages built on the server |
| Data | PostgreSQL 16, in its own container |
| Serving | gunicorn for pages and WhiteNoise for static files, behind Caddy |
| Hosting | Docker Compose, one project per app |

## The small things, and the limits

### Small things that add up

- **Email without a mail server.** The contact form hands each message to a small Cloudflare Worker, which emails it on through Cloudflare's email routing. Messages are never stored, and the server runs no mail software.
- **A health endpoint.** Each app answers a simple URL, which the deploy checks and an uptime monitor can watch. This site's answers "ok" only after asking its database a trivial question, so a running app with a broken database still shows as down.
- **Privacy by default.** Container logs go to the system journal and are kept for 14 days at most, and Caddy keeps no request log at all. Nothing records what visitors type into the tools.
- **Room to grow.** The Docker apps are plain Compose projects, so the setup can later move under a self-hosted platform such as Coolify, which would take over Caddy's job, without changing the apps.

### Limits, honestly

- **One machine is one point of failure.** If the server goes down, every app on it does too, until it is fixed or rebuilt from backups. For portfolio apps in beta, that is an acceptable risk; for anything with paying customers, it would not be.
- **It scales up, not out.** More traffic means a larger server, not more servers. That is fine for years of growth at this size.
- **It needs looking after.** Updates install themselves, but someone still has to read the alerts, renew a provider account, and run a restore test now and then. The written contract and checklists are what make that manageable for one person.

---

<div class="callout" markdown="1">
**About the names.** Docker, Caddy, Postgres, GitHub, Cloudflare, Coolify and the other products named here belong to their respective owners. This site is not affiliated with or endorsed by any of them.
</div>
