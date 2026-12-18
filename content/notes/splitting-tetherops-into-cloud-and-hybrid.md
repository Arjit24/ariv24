---
title: Splitting tetherOps into Cloud and Hybrid
summary: Why the dbt Cloud token should stay on the customer's machine, how one app became a client and a hosted website, and what a 30-second, outbound-only sync sends.
site: tetherOps Hybrid
tags: dbt, Architecture
status: published
published: 2026-12-18
position: 4
---
tetherOps chains dbt Cloud jobs into pipelines and re-runs only what failed; [another note](/notes/tethering-dbt-cloud-jobs/) explains how. To do that, it needs a dbt Cloud API token, which can start and cancel jobs in a company's dbt Cloud account. In the hosted version, now called **tetherOps Cloud**, that token lives on a server the company does not control.

**tetherOps Hybrid** splits the app in two. A client runs on the company's own machine and does all the work: it holds the token, runs the schedules and talks to dbt Cloud. A small hosted website shows the team what is happening, and lets them pause or retry. The client sends the website a status snapshot every 30 seconds, and the website never connects to the client. This note covers why it is built that way, what crosses the wire, and what that cost.

## Why Hybrid exists

### The question that started it

tetherOps began as one install for one team: one dbt Cloud account, one connection, one set of pipelines. A question from early testing exposed the limit: *so all new users share the same connection to dbt?* They did. Everyone on an install saw the same jobs, pipelines and alerts. Serving several businesses needed a different shape, and there were three obvious ones:

| Option | Good | Bad |
| --- | --- | --- |
| One install per business, on the same server | Strong isolation, no code changes | About 80 to 120 MB of memory per business, and updates and backups grow with every customer |
| One shared app for every business | One deploy, self-service sign-up | A business ID on every table and a filter on every query; one missed filter shows one company's data to another |
| A package each business runs itself | The cost moves off the server | Asking customers to run Docker felt like too much |

### The token is the real reason

All three options left one question open: **who holds the dbt Cloud token?** In the first two, the vendor does. The token can trigger any job in the account, and orchestrating jobs means storing it somewhere the scheduler can use it. A team that is careful about its data platform may reasonably refuse to hand that to a small outside service, however well it is protected.

The run logs raise the same concern. tetherOps never needs warehouse data, but dbt logs and error messages can contain table names, SQL and sometimes values. Keeping all of that on the customer's side removes the question instead of answering it.

So Hybrid takes the third option and adds a website to it: the work and the secrets stay with the customer, and only a summary leaves.

## How the app is split

<figure class="diagram">
<svg viewBox="0 0 480 242" style="max-width:480px" role="img" aria-label="The tetherOps client on the customer's machine runs every schedule, holds the dbt Cloud token and talks to the dbt Cloud API. It sends a status snapshot to the hosted app every 30 seconds, and commands come back on a connection the client opened. The token, logs and warehouse data are never sent.">
  <defs><marker id="arrow-s1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <rect class="box" x="0" y="0" width="190" height="112" rx="10"/>
  <text class="label" x="95" y="28" text-anchor="middle">tetherOps client</text>
  <text class="label mono" x="95" y="48" text-anchor="middle">customer's machine</text>
  <text class="label mono" x="95" y="74" text-anchor="middle">runs every schedule</text>
  <text class="label mono" x="95" y="94" text-anchor="middle">holds the dbt token</text>
  <path class="edge accent" d="M190 40H288" marker-end="url(#arrow-s1)"/>
  <text class="label mono" x="240" y="30" text-anchor="middle">every 30 s</text>
  <path class="edge dash" d="M290 84H192" marker-end="url(#arrow-s1)"/>
  <text class="label mono" x="240" y="104" text-anchor="middle">commands</text>
  <rect class="box accent" x="290" y="0" width="190" height="112" rx="10"/>
  <text class="label" x="385" y="28" text-anchor="middle">Hosted app</text>
  <text class="label mono" x="385" y="48" text-anchor="middle">our server</text>
  <text class="label mono" x="385" y="74" text-anchor="middle">dashboard · sign-in</text>
  <text class="label mono" x="385" y="94" text-anchor="middle">pause · retry</text>
  <path class="edge" d="M95 112V188" marker-end="url(#arrow-s1)"/>
  <rect class="box" x="0" y="190" width="190" height="52" rx="10"/>
  <text class="label" x="95" y="212" text-anchor="middle">dbt Cloud API</text>
  <text class="label mono" x="95" y="230" text-anchor="middle">trigger · watch · cancel</text>
  <rect class="box ghost" x="290" y="190" width="190" height="52" rx="10"/>
  <text class="label" x="385" y="212" text-anchor="middle">Never sent</text>
  <text class="label mono" x="385" y="230" text-anchor="middle">token · logs · data</text>
</svg>
<figcaption>Every connection starts at the client. Commands from the website come back on a request the client keeps open.</figcaption>
</figure>

The line between the two halves is simple: **the website shows; the client does.**

| | The client | The hosted app |
| --- | --- | --- |
| Runs on | The customer's laptop or server | One small server of ours |
| Holds | The dbt Cloud token, run logs, pipelines and their settings | Workspaces, people and roles, a 30-day copy of run statuses |
| Does | Everything: builds pipelines, runs schedules, Smart Retry, alerts, pipelines as code | Shows the dashboard, signs people in, and can pause a schedule or retry a failed run |
| If the other half is down | Keeps running every pipeline | Shows the client as offline after 3 minutes without a sync |

### One codebase, three parts

The code lives in one repository with three packages. `client` is the original tetherOps, almost unchanged. `hub` is the hosted app (a "hub" in the code, because "Cloud" was already the other product's name). `shared` holds what both need: styles, password hashing, the plan limits and, most importantly, the **definition of the sync messages**. The client and the hub never import each other, and a test checks that the hub's code is not inside the package customers install.

The client is a normal Python package. One line from a workspace's install panel downloads it, sets it up as a background service, adds an app window on desktops, and connects it to the workspace. Running the same line again upgrades it.

### Connecting a client

A client connects to its workspace the way a TV app signs in to a streaming account. It shows a short code; a workspace admin types that code into the website. The code is eight characters from an alphabet without look-alikes such as 0 and O, and it expires after 10 minutes. On approval the client receives its own long credential, and the website keeps only a hash of it. Disconnecting a client on the website locks it out at its next request.

## The 30-second sync

### What the client sends

Every 30 seconds the client sends a **complete snapshot**: every pipeline, plus every run started in the last 48 hours or still running. Sending everything each time sounds wasteful, but it makes the sync simple and safe. The website replaces what it had, so a lost or repeated message changes nothing, and there is no cursor to drift out of step.

<figure class="diagram animate">
<svg viewBox="0 0 360 372" style="max-width:360px" role="img" aria-label="Every 30 seconds the client opens a connection and sends a snapshot of its pipelines and recent runs. The hosted app stores it, replies with the workspace's plan, members and theme, and the client applies the reply.">
  <defs><marker id="arrow-s2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <g class="step" style="--step:0">
    <rect class="box" x="40" y="0" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="22" text-anchor="middle">Every 30 seconds</text>
    <text class="label mono" x="180" y="40" text-anchor="middle">the client opens the connection</text>
  </g>
  <g class="step" style="--step:1">
    <path class="edge" d="M180 52V78" marker-end="url(#arrow-s2)"/>
  </g>
  <g class="step" style="--step:2">
    <rect class="box accent" x="40" y="80" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="102" text-anchor="middle">A full snapshot</text>
    <text class="label mono" x="180" y="120" text-anchor="middle">pipelines · runs from the last 48 h</text>
  </g>
  <g class="step" style="--step:3">
    <path class="edge" d="M180 132V158" marker-end="url(#arrow-s2)"/>
  </g>
  <g class="step" style="--step:4">
    <rect class="box" x="40" y="160" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="182" text-anchor="middle">The website stores it</text>
    <text class="label mono" x="180" y="200" text-anchor="middle">sending it twice changes nothing</text>
  </g>
  <g class="step" style="--step:5">
    <path class="edge" d="M180 212V238" marker-end="url(#arrow-s2)"/>
  </g>
  <g class="step" style="--step:6">
    <rect class="box" x="40" y="240" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="262" text-anchor="middle">The reply</text>
    <text class="label mono" x="180" y="280" text-anchor="middle">plan · members and roles · theme</text>
  </g>
  <g class="step" style="--step:7">
    <path class="edge" d="M180 292V318" marker-end="url(#arrow-s2)"/>
  </g>
  <g class="step" style="--step:8">
    <rect class="box ok" x="40" y="320" width="280" height="52" rx="10"/>
    <text class="label" x="180" y="342" text-anchor="middle">The client applies it</text>
    <text class="label mono" x="180" y="360" text-anchor="middle">someone removed loses access</text>
  </g>
</svg>
<figcaption>The sync carries status one way and the workspace's settings the other. A failed sync is simply tried again 30 seconds later.</figcaption>
</figure>

What is in the snapshot, and what never is:

| Sent | Never sent |
| --- | --- |
| Pipeline names, folders and schedules, and whether a schedule is paused | The dbt Cloud token, or any other credential |
| Each run's status, start and end time, and how it was triggered | Run logs |
| How many jobs a run had and how many failed | Warehouse data, of any kind |
| A short error summary, cut at 500 characters | Anything from the client's alert or connection settings |
| The names of up to 20 failed models | |
| The client's version, and the address people open it at | |

The limits are written into the message definition, so a client cannot send more by accident: at most 1,000 pipelines, 500 runs, 500 characters of error and 20 failed model names per run. The error summary is the one field that comes from dbt's own text, so it could repeat whatever dbt put in its message, such as a table name. That is why it is cut short.

### What comes back

The website's reply carries the workspace's side of things:

- **The plan.** Free, Team or Business decides which features the client unlocks. There are no licence keys to paste: the plan simply arrives with every sync. A client that has not heard from the website for 14 days falls back to Free, which keeps running.
- **Who may sign in, and with what role.** Someone removed from the workspace loses access to the client within one sync.
- **The theme**, chosen once by the platform admin.

### Pause and retry without reaching in

Pausing a schedule or retrying a failed run from the website looks like the website acting on the client. It is not. The client keeps one request open to the website, 25 seconds at a time. When someone presses Retry, the command comes back on that request; the client runs it through the same code as its own Retry button, reports the result and syncs at once, so the dashboard updates within seconds. A command not picked up within 10 minutes expires, so a laptop that wakes up the next morning does not act on yesterday's click. Both sides write it to their audit logs.

Because every connection starts at the client, the customer opens no ports and changes no firewall rules.

## Signing in

People sign in to the client through the website. The client sends them there, the website checks that they belong to the client's workspace, and they come back signed in with their workspace role. The client never sees a password; it only receives a one-time code it can redeem with its own credential, the same pattern as "Sign in with Google".

- A sign-in lasts a day.
- Running, cancelling and retrying never ask again. Saving a change to a pipeline asks for the password again on the website if the last sign-in is over an hour old.
- If the website is down, pipelines keep running and people already signed in stay signed in.

That leaves one gap: the website is down, nobody is signed in, and a pipeline needs fixing. For that, each workspace has a **recovery code**, shown once to its admin. To keep it from becoming a back door, it only works when the client has not synced for 10 minutes *and* a fresh check confirms the website is unreachable. It signs in one admin for 8 hours, works once, and its use is reported to the website at the next sync, where an admin issues a new one.

## The trade-offs

| Gained | Given up |
| --- | --- |
| The token, logs and data never leave the customer | The customer runs something: a background service on a laptop or server |
| Pipelines keep running if the website is down | The website's view can be up to 30 seconds old |
| No inbound ports, no firewall changes | Commands wait for the client to ask; an offline client cannot be reached at all |
| The website stays small: no scheduler, no dbt credentials | Two apps, a wire format and two databases to keep compatible |
| Each business is isolated by its own client | Each client is one process; a second one would fire every schedule twice |

The laptop case deserves a word. A scheduler on a laptop stops when the lid closes. Where the client runs is the customer's choice; the product just copes with it. dbt Cloud runs keep going in the cloud and are picked up again on wake, each pipeline's missed-run policy decides what happens to schedules that were due, and the website shows the client as offline in the meantime.

A determined customer could also edit the client's code to unlock features. The checks keep honest customers honest and make misuse visible; the terms of use cover the rest.

## What was hard

- **Seeing where the product actually was.** The first round of work packaged the client, added licence keys and plan limits, and made it installable. Running it showed the problem: it was still tetherOps Cloud, installed on a laptop. Everything that makes Hybrid worth having, the shared dashboard, sign-in and the team's view, lived in the hosted app, and none of that existed yet. The plan was rewritten around the website.
- **Making licensing smaller.** The first design had the website issue signed, expiring licence tokens, with grace periods and a read-only mode. Explained plainly, it was a lot of machinery for one question: *which plan is this customer on?* The answer now travels with every sync, and the signed-token design was dropped before it shipped.
- **An emergency door that is not a back door.** The recovery code went through several rounds of rules before each one had a reason and a test: only during an outage, only once, only for 8 hours, always reported.
- **Two halves, one codebase.** Keeping the client and the hub from importing each other, versioning the wire format from the first message, and checking that the hub's code stays out of the customer package all had to be decided early, because they are expensive to add later.
- **Time zones.** Two databases, two machines and timestamps crossing between them: every time is stored and compared in UTC, and the code converts at every boundary rather than trusting either side.

About 420 automated tests cover both halves, 85 of them for the hosted app.

## What's next

- **Email.** Invitations and alerts from the website need an email account; until then, invitation links are shown to copy, and the "client offline" alert waits for it.
- **Native installers.** Signed installers for macOS and Windows, and a menu-bar icon, instead of a one-line install.
- **More ways to sign in,** such as Google and Microsoft accounts on the website.
- **Payments** on the website, so a workspace can change its own plan.

tetherOps Cloud carries on for teams who are happy for it to hold the token. Hybrid's client began as a copy of Cloud, so the two share the same orchestration engine; changes to it are carried across between the two by hand.

---

<div class="callout" markdown="1">
**About the names.** tetherOps is an independent project. It is not affiliated with or endorsed by dbt Labs, Inc. dbt and dbt Cloud are trademarks of dbt Labs, Inc.; Google and Microsoft are trademarks of their owners.
</div>
