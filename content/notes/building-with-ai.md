---
title: How I build with AI coding assistants
summary: What I hand to the AI, what I keep, how a change is planned, split and checked, and what has gone wrong, with the numbers from the apps' own history.
site: ariv24.com
tags: AI, Workflow
status: draft
position: 10
---
Every app on this site was built with AI coding assistants. The About page says so in one line: AI writes much of the code with me, and I decide what gets built, review every change, and run and maintain each app myself. This note is the long version, because "built with AI" can mean anything from autocomplete to letting a tool run unattended, and the difference matters.

Everything below comes from the repositories themselves: the instruction files, the written plans and the git history. Where a number appears, the last section says how it was counted.

## What the AI does

Most of the typing. I describe a change in plain words, the assistant reads the code, proposes an approach, writes the change and its tests, runs them and fixes what fails. It also does the dull work that makes a project feel finished: migrations, form validation, empty states, README updates, the third copy of a pattern I have already approved twice.

The history shows how much. Across the six repositories behind the hub and the five apps, **757 of 857 commits (88%)** carry an AI co-author line. The rest are mine alone, or merges and fixes I made by hand. I would rather say that plainly than leave a reader to guess.

## What I keep

The decisions that are hard to undo, and the ones that depend on knowing the person the app is for.

- **What gets built, and what does not.** The assistant will happily build anything I describe. It will not tell me that a fifth app dilutes the other four. [Your view: one example of an idea you rejected, or a feature you cut, and why.]
- **The constraints.** Cost, who maintains it, what data it may touch. These are written down before any code is, in plain sentences the assistant must read.
- **Architecture.** One Django project with one app per tool, one server for all the sites, a rule that no app publishes a port. I chose these; the assistant fills them in.
- **Licensing and privacy lines.** XrefCodes does not serve licensed code sets until the licence is checked. Ginkgo never uploads a file. Orvel keeps no personal data on its account server. A tool optimising for "working" will cross these without noticing, so they are stated as rules, not left to taste.
- **Running it.** I deploy, back up, restore and answer for each app. If the assistant is wrong at 2 a.m., it is my server.

## Standing instructions: the file the assistant reads first

Each repository has a `CLAUDE.md`: a file the assistant reads at the start of every session. It is the closest thing to onboarding a new colleague, and it is where most of my influence on the code lives.

They are not all alike, and the differences are informative:

- **Orvel's** opens with "read the plan before starting any task" and lists rules: no country-specific logic in the core, modules never import each other's models, every view requires sign-in, one focused change per commit with tests. It also ends each section with *how* things are done here, such as which helper to call for an audit-log entry, so the assistant reuses what exists instead of inventing a second way.
- **XrefCodes'** is long, because that project is long. It records the owner's constraints ("easy to maintain" beats clever; no Kubernetes, no microservices), what was decided and why, and a licensing section headed "do not violate these".
- **They also hold scars.** XrefCodes' file records that a cleanup step twice deleted shared reference data (about 300,000 rows the second time), and says never to run loaders against the live dev database. That is a rule that exists because of an incident, written so the next session cannot repeat it.

[Your view: how the instruction files changed as you went. What did you add after the first project that you now put in on day one?]

## How a change is planned and split

Small changes just go: describe, build, check. Bigger ones follow a pattern you can see in the plan files.

1. **A review first.** For this site, a review of the live pages on 18 December 2026 asked who the site is for and what a hiring manager would still want to know. That review is why this note exists.
2. **A written plan.** The result is a file, not a chat: `docs/PORTFOLIO_FIXES_PLAN.md` for the earlier round, `docs/CONTENT_PLAN.md` for this one. Each lists numbered steps, which files each step owns, and how much effort it deserves. Mechanical steps get a small, cheap setup; steps that need judgement about facts or design get more.
3. **Parallel sessions with separate files.** Each step runs in its own session and its own git worktree, so two never edit the same file. The plans say so explicitly: no overlaps, or the work waits its turn.
4. **One pull request per step.** Each ends in a PR that I read before it lands. Nothing publishes itself: this note is a draft until I say otherwise, like the others.

Inside one session, the same idea applies at a smaller scale. Work that fits in a single file, such as a function, a test file or boilerplate, can go to a smaller model running on my own machine, given a short spec and the path of the files to read. The main assistant keeps the cross-file and design decisions, then checks what the smaller model wrote with the tests or the diff instead of retyping it.

[Your view: do you plan this carefully every time, or only for bigger changes? When do you skip the plan?]

## How it is checked

The assistant is a fast, tireless colleague who is sometimes confidently wrong. So the checking is built to not depend on my attention alone.

- **Tests come with the change.** Orvel's note counts 917 test functions, about 16,000 lines, run against SQLite and Postgres. Some of them test rules rather than features: invoices cannot be edited after they are issued, stock cannot go below zero, and direct SQL that tries to is refused.
- **Checks that fail loudly.** A migrations check, linting and formatting on every push; a site check that refuses a module with a broken manifest; a test that fails if a table has no access declaration. A rule I can express as a failing test is a rule I do not have to remember.
- **A deploy that tests first.** Every push to this site's main branch is tested, then deployed, then checked from outside through a health endpoint. A bad change is visible in minutes.
- **I read the diff.** Not every line with equal care. Data models, anything that touches permissions or money, and anything irreversible get the closest reading.

[Your view: what do you look at first in a diff? Is there a kind of change you never accept without running it yourself?]

## What goes wrong

- **Plausible and wrong.** The most common failure is code that reads well and does the wrong thing: a query that is correct on SQLite and slow over a network, a rule applied in the view but not in the database.
- **Confident about the past.** Assistants remember how a library worked a year ago. Facts about a version, a licence or a price have to come from the source, not from the model.
- **Scope creep.** Asked to fix one thing, an assistant will often tidy three others. This is why the plans name the files each step owns, and why unrelated problems go on a follow-up list.
- **Silent destruction.** The cleanup incident above is the sharpest example. Anything that deletes or overwrites now needs me to look at the target first.
- **Drift between sessions.** Two sessions in one checkout can step on each other. Separate worktrees and explicit staging fixed that.

[Your view: the mistake of the AI's that cost you the most time, and what you changed afterwards.]

## What I would tell someone starting

1. **Write the constraints down before the code.** Cost, privacy, who maintains it. The assistant optimises for what it is told.
2. **Put your rules where they are checked.** An instruction file helps; a failing test helps more.
3. **Keep the unit of work small enough to read.** One focused change, with tests, per commit.
4. **Run it yourself.** If you cannot deploy, restore and debug the thing, you do not own it.
5. **Keep the decisions.** What to build, what to leave out, and what is never allowed.

[Your view: the one piece of advice you would give a friend, and what surprised you most about working this way.]

## How the numbers were counted

On 18 December 2026, in a read-only pass over each repository with `git log --all`:

- Commits with an AI trailer: commits whose message contains `Co-Authored-By: Claude`, counted per repository and summed. Totals are all commits on all branches.

| Repository | AI co-author | All commits |
|---|---|---|
| This site | 74 | 89 |
| XrefCodes | 259 | 275 |
| Orvel | 178 | 234 |
| tetherOps Cloud | 50 | 51 |
| tetherOps Hybrid | 103 | 105 |
| Ginkgo | 93 | 103 |
| **Total** | **757** | **857** |

- Pull requests: merged pull requests on this site's repository, 15, from the hosting service's list. Orvel's 43 and Ginkgo's 3 are merge commits titled "Merge pull request". The other three repositories were committed to main directly, so they have no PRs to count.
- Test counts are quoted from the notes already published, not re-counted here.
- Sudoku Solver is not in the table; its history was not part of this count.
