---
title: Inside Orvel: a small-business app where each business owns its database
summary: From one Postgres schema per business on a shared server to one database per business that the business owns, with the database itself enforcing who may do what.
site: Orvel
tags: Django, PostgreSQL, Security, Desktop apps
status: published
published: 2026-12-18
position: 3
---
A small business of five people often runs on a mix of paper, spreadsheets and a handful of online services, each holding a piece of its customers, stock and money. The software that pulls it all together is usually a subscription that keeps the data on someone else's servers.

Orvel is one installable app for a business of 1 to 20 people: Contacts, CRM, Orders and invoices, Inventory, Projects and time tracking, Expenses, Appointments with online booking, People, Leave and Reports. Each business switches on the modules it needs. Its central promise is about data: **records stay on the business's own computer, or in a database the business owns, and never on Orvel's servers.**

This note follows how that promise changed the architecture: from a hosted app with one database schema per business to a desktop app where each business has its own database, and what it took to let a team share that database safely.

## Where it started: one schema per business

Orvel's predecessor was a hosted retail app for inventory and invoicing. It ran on Django 4.2 with Postgres and `django-tenants`: **one Postgres schema per business**, each business on its own subdomain, and a shared public schema holding the list of businesses and the signup pages.

<figure class="diagram">
<svg viewBox="0 0 560 230" role="img" aria-label="Before: one server holds one Postgres database with a public schema and one schema per business. After: each business has its own database, either SQLite on one computer or a Postgres database the business owns.">
  <text class="label small muted" x="130" y="14" text-anchor="middle">Before: hosted, schema per business</text>
  <text class="label small muted" x="430" y="14" text-anchor="middle">Orvel: database per business</text>
  <rect class="box" x="0" y="26" width="260" height="200" rx="10"/>
  <text class="label" x="130" y="50" text-anchor="middle">One server, one Postgres</text>
  <rect class="box ghost" x="20" y="64" width="220" height="34" rx="8"/>
  <text class="label mono" x="130" y="86" text-anchor="middle">public: businesses, signup</text>
  <rect class="box accent" x="20" y="108" width="220" height="30" rx="8"/>
  <text class="label mono" x="130" y="128" text-anchor="middle">schema: business A</text>
  <rect class="box accent" x="20" y="146" width="220" height="30" rx="8"/>
  <text class="label mono" x="130" y="166" text-anchor="middle">schema: business B</text>
  <rect class="box accent" x="20" y="184" width="220" height="30" rx="8"/>
  <text class="label mono" x="130" y="204" text-anchor="middle">schema: business C …</text>
  <rect class="box ok" x="300" y="26" width="260" height="92" rx="10"/>
  <text class="label" x="430" y="52" text-anchor="middle">Business A, one computer</text>
  <text class="label mono" x="430" y="74" text-anchor="middle">desktop app</text>
  <text class="label mono" x="430" y="92" text-anchor="middle">SQLite in its data folder</text>
  <rect class="box ok" x="300" y="134" width="260" height="92" rx="10"/>
  <text class="label" x="430" y="160" text-anchor="middle">Business B, a team</text>
  <text class="label mono" x="430" y="182" text-anchor="middle">several desktop apps</text>
  <text class="label mono" x="430" y="200" text-anchor="middle">→ its own Postgres (e.g. Neon)</text>
</svg>
<figcaption>Schemas keep businesses apart on a shared server. Owning the database removes the need to keep them apart at all.</figcaption>
</figure>

Schema-per-tenant is a good design for a hosted product. Each business's tables are separate, so a missing filter in a query can't show one shop another shop's invoices, and a single migration updates every business. But it puts every business's data on one server run by someone else, which was exactly what the new app was meant to avoid.

Planning a desktop version made the decision blunt: **one install is one business.** The tenant layer would have to go, replaced by a single business profile. The old app had about 5,100 lines of Python, 3,015 of them in one views file, and its tests were a three-line stub. So Orvel started as a fresh codebase on 22 November 2026, built from the start around one business per install, and the useful parts came across later: the tax engine, stock locations, CSV import, and the desktop launcher and packaging.

The schema-per-business idea isn't dead. A hosted version, for businesses that don't want to run a database, is the natural place for it to return.

## The constraints

- **Data stays where the owner chooses**: their computer, their own server, or their own cloud database. Nothing is sent to Orvel. No telemetry.
- **Installation takes one step.** If it needs a terminal, it isn't finished (Docker on a server excepted).
- **It works offline** on a single computer, with every front-end library vendored and no CDN.
- **Secure by default**: every page needs sign-in, passwords are hashed with Argon2, five wrong passwords lock a username for 15 minutes, idle sessions expire, and every change is in an audit log that can't be edited.
- **A generic core.** No country, tax or industry rules in the core; those are plugins. The first is India GST.

## Key decisions

### One app, modules switched on and off

Every module is a Django app that is always installed but enabled per business. Each declares a manifest: its key, the modules it needs, its menu entries and permissions. A module can't be switched on before the modules it needs, or off while others depend on it.

Modules talk through service functions and signals, never by importing each other's models. That keeps each one independent and makes the hand-overs explicit: a won deal becomes a quote, a quote becomes an order and an invoice, fulfilling it takes goods out of stock, and billable hours or an appointment go on an invoice in one click.

### A Django app that installs like a desktop app

On a desktop, Orvel is Django served by waitress on `127.0.0.1`, inside a native window from pywebview, packaged with PyInstaller. Version 0.5.0 ships as a 38 MB Windows installer and 63 to 64 MB macOS disk images, built by CI for Apple silicon, Intel and Windows.

The database and secret key live in a data folder outside the app, so an update never touches them. The desktop app takes a backup before every update and once a day, and any backup restores on the same computer or a new one.

## Team mode: sharing a database you own

A single computer runs on SQLite. The question was how several people share one business without Orvel hosting anything. Website accounts, hosted Orvel and sync between computers were all weighed. The choice: **every install of a team connects to one Postgres database the business owns.** A free Neon project is enough to start; when the business grows, it pays its database provider, not Orvel. One database is one business, so there are no tenants to keep apart.

That moves the hard problem somewhere new. Orvel runs on each staff member's own computer, so anything stored there can be read by that person. A shared database password in a config file would give every employee full access to everything, from outside the app.

### No password with real rights on any computer

So no computer stores one. Each person has their **own Postgres login**, whose password is derived from their Orvel password at sign-in (Argon2id with a per-person salt) and held only in memory. Signing in to Orvel *is* connecting to Postgres as that person.

<figure class="diagram">
<svg viewBox="0 0 560 330" role="img" aria-label="Sign-in in team mode: the install holds only a gate login, which can call one function returning a person's role name and salt. Orvel derives that person's database password from their Orvel password, connects as them, and the database's grants, row rules and triggers limit what they can do.">
  <defs><marker id="arrow-o1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <rect class="box" x="0" y="0" width="250" height="64" rx="10"/>
  <text class="label" x="125" y="26" text-anchor="middle">This computer keeps</text>
  <text class="label mono" x="125" y="46" text-anchor="middle">host, database, gate login</text>
  <path class="edge" d="M250 32H300" marker-end="url(#arrow-o1)"/>
  <rect class="box ghost" x="304" y="0" width="256" height="64" rx="10"/>
  <text class="label" x="432" y="26" text-anchor="middle">Gate: one function, no tables</text>
  <text class="label mono" x="432" y="46" text-anchor="middle">login_info(name) → role, salt</text>
  <path class="edge" d="M432 64V96" marker-end="url(#arrow-o1)"/>
  <rect class="box accent" x="304" y="98" width="256" height="64" rx="10"/>
  <text class="label" x="432" y="124" text-anchor="middle">Derive the password</text>
  <text class="label mono" x="432" y="144" text-anchor="middle">Argon2id(Orvel password, salt)</text>
  <path class="edge" d="M304 130H254" marker-end="url(#arrow-o1)"/>
  <rect class="box" x="0" y="98" width="250" height="64" rx="10"/>
  <text class="label" x="125" y="124" text-anchor="middle">Connect as that person</text>
  <text class="label mono" x="125" y="144" text-anchor="middle">in memory only, never on disk</text>
  <path class="edge" d="M125 162V194" marker-end="url(#arrow-o1)"/>
  <rect class="box ok" x="0" y="196" width="560" height="134" rx="10"/>
  <text class="label" x="280" y="222" text-anchor="middle">The business's database enforces the app's rules</text>
  <text class="label mono" x="280" y="248" text-anchor="middle">grants per role and permission, generated from each module</text>
  <text class="label mono" x="280" y="270" text-anchor="middle">row rules: leave, timers and secrets seen by their own people</text>
  <text class="label mono" x="280" y="292" text-anchor="middle">triggers: issued invoices locked, payments append-only</text>
  <text class="label mono" x="280" y="314" text-anchor="middle">a change log no login can edit</text>
</svg>
<figcaption>A stolen laptop holds a gate login that can read no tables. Everything else needs a person's password.</figcaption>
</figure>

The install keeps only the database's address and a **gate login** whose single right is to call one function, which returns a person's role name and salt, or nothing. With those, Orvel derives the password, opens a connection as that person (a failure counts as a wrong password), and then runs the normal checks, including the two-step code. A custom database backend picks the right login per request. Restarting the app signs everyone out, because the derived secrets were never written down.

### The database enforces what the app enforces

If a person can connect to Postgres with their own login, they can also use any SQL tool with it. So the database has to refuse what the app refuses.

- **Grants are generated, not written by hand.** Each module declares, in a `db_access.py` next to its models, which permissions may read or write which tables and columns. A command applies the grants after every migration, so they can't drift, and `manage.py check` fails if any table has no declaration.
- **Row-level security** covers per-person data: a leave request is visible only to the person, their manager and those who approve leave; a running timer only to its owner; two-step secrets and recovery keys only to their owner.
- **Business rules are also database rules.** Issued invoices and bills can't be changed, stock movements and payments can only be added, stock can't go below zero, and invoiced hours are locked. Tests prove that direct SQL is refused.
- **The database keeps its own change log**: a trigger on every table records the table, row, action, changed columns and the login that made the change. No login can edit or delete it. It records column names, never values, so it holds no secrets.

What's left is stated plainly in the docs: someone who knows a person's actual password can use SQL to do what that person can already do in the app, and the change log records it. Two-step sign-in doesn't protect that route, so team mode requires strong passwords.

### Private HR data, encrypted per person

People's private details (home address, birthday, emergency contact) and documents such as contracts are encrypted, so a database login sees only ciphertext. The first plan was to wrap the business's HR key once per allowed person, with a key derived from that person's password. That would have meant a new Manager couldn't be given access until they typed their password while someone holding the key was also signed in.

The built version uses a key pair per person instead (X25519, with the private half locked under their password by Argon2id and AES-GCM). Whoever holds the HR key can seal it to anyone allowed, whether or not they are signed in. A password reset retires a key rather than deleting it, so nothing is lost as long as one key holder remembers their password or an Owner has a current recovery key.

## What was hard

**Every query is a network round trip.** On SQLite a query costs microseconds; in team mode each one crosses the internet to the business's database, tens of milliseconds each. A page's query count became its speed. Every main page now has a test with a query budget, aiming at 15. Every signed-in page spends 10 before it reads anything of its own (session, user, business profile, enabled modules, permissions, role, saving the session), so the budget leaves room for about five things per page. The dashboard shows first and loads its panels afterwards, at 37 queries. Setting up team mode measures the round trip and warns above about 80 ms: pick a region near you.

**Connections are a scarce resource.** The free plans were checked before building: Neon's smallest compute allows about 105 direct connections, Supabase's free plan 60. Each install holds at most one connection per busy server thread (waitress runs 8) for up to 5 minutes, and a desktop window rarely keeps more than 2 or 3 busy. That fits roughly 25 to 30 computers on Neon and about 10 on Supabase, so Neon is the recommendation.

**Not everything can be secret and shared.** The email password is readable only by Owners. Rather than skip emails sent by Staff and Managers, Orvel queues them, and an Owner's computer sends them. A business that needs email to go at once keeps an Owner's computer open.

**Some trade-offs stay trade-offs.** The gate login's password is in every install's config, and it isn't changed when someone is removed: changing it would lock out every other computer until each was invited again. What it guards is small (it reads no tables and only returns a role name and a salt), and removing a person disables their own login at once. Background jobs need the same care: daily jobs and backups take a database lock and record their last run in the database, so they run once per business, not once per computer.

## Numbers

| What | Number |
| --- | --- |
| Modules | 10, plus the India GST plugin |
| Releases | 5, from 0.1.0 on 27 November to 0.5.0 on 7 December 2026 |
| Commits | 232 in 16 days |
| Python, outside tests and migrations | about 30,000 lines |
| Tests | 917 test functions, about 16,000 lines, run on SQLite and Postgres 16 |
| Query budget per page | 15 (10 of them shared by every page) |
| Desktop installers | 38 MB (Windows) to 64 MB (macOS Intel) |

## Accounts without personal data

The newest piece gives every install an Orvel account without Orvel knowing who anyone is. An account is a random number, like a Mullvad account: one per business and one per person, 100 random bits written as 20 characters. The server stores only a keyed hash of each number, a role and devices' public keys: no names, emails, phone numbers or business names. Labels like "front desk" are encrypted in the app with a key from the business number, which the server never holds.

People still sign in locally with their Orvel password. The app checks back with the server every 4 hours when online, warns after 2 days without a check, and becomes read-only (never locked, never mid-session) after 14.

## What's next

- **Code signing**, so macOS and Windows stop warning about an unrecognised app.
- **Upgrading older installs to accounts**, and a self-hosted accounts server for businesses that want one.
- **Phones in team mode**, through the installable web app.
- **A hosted Orvel** for businesses that don't want to set up a database: the one place where a schema per business might come back.
- **A pilot business** running Orvel alongside its existing system for a month or two before it becomes the only record.
