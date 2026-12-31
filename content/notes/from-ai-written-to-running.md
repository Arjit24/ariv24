---
title: From AI-written to running
summary: What happens between an AI writing the code and an app people can rely on, including what broke.
site: ariv24.com
tags: AI, Workflow
status: published
published: 2026-12-31
position: 1
---
AI can write an app in an afternoon. Whether you can rely on it a month later depends on everything around the code: what you chose to build, how you checked it, and what happens when it breaks.

Across six repositories behind this site and its apps, 762 of 862 commits (88%, up to 18 December 2026) were co-written with an AI assistant. Here is the rest of the work, in six steps.

## 1. Decide what's worth building

The assistant will build anything I describe. It won't tell me that one more app can weaken the rest. So I check each idea against one line: fewer, deeper tools. If a chat window can already answer it well, I leave it. If it needs official data, firm rules or privacy, it earns a place.

## 2. Write the rules down first

Cost, privacy, licensing and who maintains it go in a file the assistant reads before it starts. Some rules came from accidents. While testing a loader on my development database, I deleted a shared row, and everything linked to it went too. It happened twice, and the second time took about 300,000 rows. I recovered both times. Now loaders may add or update shared data, never delete it.

## 3. Check it in ways that don't depend on me noticing

AI code often reads well and is still wrong. A rule I can turn into a failing test is a rule I don't have to remember. Orvel has 917 tests, and some protect the records themselves: an issued invoice can't be edited and stock can't go below zero, even by going straight to the database.

Tests only catch what someone thought of, so I also try real cases. XrefCodes' first search looked fine on my examples. Then I searched "diabetes" and saw 5 of 1,127 matching diagnosis codes. I now judge search on a list of real queries.

## 4. Put it live the same way every time

Every push to this site is tested. If the tests fail, or never run, nothing goes live. If they pass, the server updates itself, and a check from outside confirms that the app and its database answer. No step depends on my memory.

## 5. Prove you can get it back

XrefCodes and this site are backed up every night to a different company. Testing a restore showed me why that isn't enough: the backup tool was newer than the database, so its files wouldn't load. They had looked fine. Now XrefCodes' restore is tested too, in a throwaway database.

## 6. Keep it running

Someone has to read the alerts, renew the accounts and answer when it breaks. AI hasn't taken that job from me. It's also the part that tells you whether an app was worth building.

## Before you put an AI-built app live

- Can you say in one sentence who it's for and what it must never do?
- Are the rules that protect people's data written as tests?
- Have you tried it with real, messy input?
- Can a stranger see or change someone else's data?
- Are passwords and keys kept out of the code?
- If the tests fail, does the release stop?
- Have you restored a backup, not just made one?
- Who finds out when it breaks, and how?

More detail: [how it's hosted](/notes/hosting-django-on-one-small-server/) and [inside XrefCodes](/notes/inside-xrefcodes/).
