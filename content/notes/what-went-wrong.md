---
title: What went wrong, and what it changed
summary: Six real mistakes from building these apps, how each was found, and the rule it left behind.
site: ariv24.com
tags: Lessons, Process
status: draft
position: 8
---
Every note here explains how something works. This one is about where I was wrong. Each mistake below really happened, and each left a rule behind that I still use. Where there's a longer write-up, I link to it.

## 1. I deleted a shared row, twice (XrefCodes)

While building the SNOMED CT loader I tested it against real data in my live development database, not a throwaway copy. Cleaning up afterwards, I deleted the shared `snomed` code-system row. Every concept and every value-set membership under it went with it, because the database was set up to cascade the delete. The second time, about 300,000 rows disappeared.

Both times I recovered fully, with a repair script that re-synced every value set's membership from the source. That only worked because I had confirmed first that no value set in the database had more than one stored version, so a re-sync couldn't pick the wrong one.

What changed: loaders may only create or update shared rows, never delete them. Anything that touches a shared code system is tested on an isolated database. The admin data jobs in the plan take a `pg_dump` before every load, and reloads may only create or update, never delete.

The same loader gave me a smaller lesson. SNOMED's files are tab-separated with no quote characters, and Python's CSV reader assumes quotes exist. A real description containing a `"` made it swallow the following lines until it crashed. The fix was one setting. Finding it took real data, which my sample files hadn't had.

More in [Inside XrefCodes](/notes/inside-xrefcodes/).

## 2. I trusted an API's name for a feature (XrefCodes)

Healthcare quality measures change their code lists every year, so XrefCodes needs to show how a value set differs between versions. The VSAC API has a `valueSetVersion` parameter that looks made for this. It doesn't do it. It re-expands the *old definition* against *today's* code systems, which makes every version look identical.

The real history comes from the annual release manifests. XrefCodes now loads those instead: 663 measure value sets across the 2023 to 2026 releases, about 474,000 member rows, stored separately so search and the query builder never see them. One more trap: for a release that doesn't contain a value set, VSAC answers with an empty list, not an error, so the loader has to skip empties.

What changed: before building on an API field, I check what it returns on a case where I already know the answer.

More in [Inside XrefCodes](/notes/inside-xrefcodes/).

## 3. My first search looked fine and wasn't (XrefCodes)

Search is the core of the product, and the first version worked on my test queries. On real queries it didn't. A single global result cap let SNOMED's size crowd out smaller code systems: for "diabetes" the ICD-10-CM section showed 5 of its 1,127 real matches. Fuzzy matching made it worse for code-shaped queries: "E11.9" matched a SNOMED concept whose whole display text was "9".

The fix was in two parts. Each code system got its own section with a link to its own full results page. Then I rewrote the search to try word matching first, on a full-text index, and only fall back to fuzzy matching when nothing matches at all. I measured it on 26 real queries: 21.2 seconds in total before, 3.0 seconds after, and near-misses like "Contusion of breast" were gone from the top results for "breast cancer".

What changed: I judge search on a list of real queries with real counts, not on the three queries I happened to type. I also decided in writing that a separate search engine would only come in if Postgres genuinely stopped being enough.

More in [Inside XrefCodes](/notes/inside-xrefcodes/).

## 4. I almost kept building on a codebase I couldn't change (Orvel)

Orvel's predecessor was a business-management app where every business had its own database schema on a shared server. That is a good design for a hosted product. It was the wrong one for what I now wanted: an app where one install is one business and the data stays on the owner's side.

The numbers settled it. About 5,100 lines of Python, 3,015 of them in one views file, and the tests were a three-line stub. That is a prototype, not a foundation.

I started a fresh codebase on 22 November 2026 and carried over only the parts that had earned it: the tax engine, stock locations, CSV import, and the desktop launcher and packaging. The new project then went from nothing to 232 commits and 917 test functions in 16 days, with modules that talk through service functions and never import each other's models.

What changed: I count lines and tests before deciding to build on something, and I'm willing to start again and keep only the parts that work. The schema-per-business idea isn't dead either; a hosted version is where it fits.

More in [Inside Orvel](/notes/inside-orvel/).

## 5. I built the easy half first (tetherOps Hybrid)

tetherOps Hybrid runs part of the product on a customer's own machine and syncs with a hosted hub. My first round of work packaged the client, added licence keys and plan limits, and made it installable. Then I ran it, and saw what I had made: tetherOps Cloud, installed on a laptop. The shared dashboard, sign-in and team view, everything that makes Hybrid worth having, lived in the hosted half, which didn't exist yet. I rewrote the plan around the website.

A second case of the same habit was licensing. My first design had the website issue signed, expiring licence tokens, with grace periods and a read-only mode. When I tried to explain it in plain words, it was a lot of machinery for one question: which plan is this customer on? The answer now travels with every sync, and the token design was dropped before it shipped.

What changed: I run the real thing end to end as early as I can, and I explain a design out loud before building it. If the explanation needs more than a sentence for the problem, the design is too big.

More in [Splitting tetherOps into Cloud and Hybrid](/notes/splitting-tetherops-into-cloud-and-hybrid/).

## 6. A backup that looked fine and couldn't be restored (hosting)

A backup file proves nothing until you restore it. The restore test for XrefCodes showed the problem: the server's own copy of Postgres' dump tool was newer than the database, and its dumps wouldn't load back into the older version. A backup like that is worse than none, because it looks fine.

The job now uses the dump tool that matches the database version, and it has a restore test that rebuilds the backup in a throwaway database and checks that the core tables have rows. On the first real backup, 82 MB, that test passed. The same work turned up a second surprise: the Debian package of `rclone` (version 1.60) failed against the storage provider.

What changed: a backup isn't done until it has been restored. Both the restore script and the test are part of the job.

More in [One small server, several apps](/notes/hosting-django-on-one-small-server/).

## The pattern

Reading these six together, the mistakes aren't random. Two of them (the search, the backup) looked fine until they met real queries or a real recovery. Two (the predecessor, Hybrid) were me carrying on with a plan before checking what I actually had. One (`valueSetVersion`) was believing a name. And one (the deleted row) was testing something destructive on data I needed.

The rules that came out of them are small and I now apply them from day one: test destructive code on a copy, judge on real queries with real counts, count what exists before building on it, run the whole thing early, and prove the recovery path before relying on it.

The opposite case is worth a mention. In the Sudoku solver, two completely different methods both needed exactly 172 guesses on one puzzle. That looked like a bug, so I checked it as one: I logged every guess from both solvers and compared. The logs were identical, on that puzzle and on all 328 puzzles tried, because the two methods turn out to be the same search. Not every strange result is a mistake, and the only way to know which is to check. That story is in [Solving sudoku five ways](/notes/solving-sudoku-five-ways/).
