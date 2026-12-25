---
title: Apps I chose not to build
summary: My backlog is longer than my list of finished apps. The test that decides what stays on it, and the time I got the test half wrong.
slug: apps-i-chose-not-to-build
site: ariv24.com
tags: Product, Principles
status: draft
position: 9
---
Every project has a backlog, and mine is longer than the list of apps on this site. The apps show what I can build. The backlog shows how I decide.

## The rule

My plan has one line I check ideas against: **fewer, deeper tools.** Favor things with state, rules, authoritative data or privacy needs that a chatbot cannot replace.

If I can paste the problem into a chat window and get a good answer, a tool adds little. If the answer has to come from a dataset I can trust, follow rules that must hold every time, or keep private data away from a third party, a tool earns its place.

Two ideas were dropped outright: an ICD-9 to ICD-10 crosswalk and a lab unit converter.

## The ones I got half wrong

The plan also set aside a group of generic utilities: a regex tester, a cron explainer, a JWT decoder and the like. It called them "low value now that AI covers them", worth building only as cheap extras.

Then I built [Ginkgo](/notes/inside-ginkgo/), which has a regex tester, a JWT decoder and a set of CSV tools.

The rule didn't change. I had been judging those tools by what they do, and by that measure they are small. What matters is where they run. Decoding a token with an online tool, or a chatbot, means handing the token to someone else's server. The same small tool is worth having when nothing leaves your device. "Privacy needs" was in the rule from the start. I hadn't applied it to anything that small.

The cron explainer is still not built. A cron line isn't private, and a chat window explains it well.

## Still waiting

- **After the main apps:** an HL7 v2 message viewer, a FHIR validator, an NPI lookup and an SQL-to-ER-diagram tool.
- **Maybe later:** a webhook inspector, a data-contract engine and an X12 837/835 viewer.

Several of these pass the test. HL7 and X12 messages describe real patients, so a viewer that works entirely in the browser has a clear reason to exist. Passing the test puts an idea in the queue. It doesn't move it to the front.

## Designed, not built

A **terminology mapping assistant** would match a hospital's local codes to standard ones. It uses AI, but the AI is never the source of truth: the model can only choose from candidates found in the code dataset, every code is checked against the database, and a person confirms each row.

## What passing looks like

XrefCodes has authoritative data. tetherOps enforces an order that has to hold every night. Orvel keeps a business's records. Ginkgo keeps files on your device.

Sudoku Solver passes none of these tests. It's filed under Fun, and that is reason enough.
