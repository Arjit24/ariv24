---
title: Apps I chose not to build
summary: My backlog is longer than my shipped list. The test that decides what stays on it.
slug: apps-i-chose-not-to-build
site: ariv24.com
tags: Product, Principles
status: draft
position: 9
---
Every project has a backlog, and mine is full of ideas that sounded good for an afternoon. What matters more than the list of things I built is the list of things I didn't.

## The rule

My plan has one line I check every idea against: **fewer, deeper tools.** Favor things with state, rules, authoritative data or privacy needs that a chatbot cannot replace.

If I can paste the problem into a chat window and get a good answer, a tool adds little. If the answer has to come from a dataset I can trust, follow rules that must hold every time, or keep private data away from a third party, a tool earns its place.

## Dropped

- **ICD-9 to ICD-10 crosswalk.** [why: the plan only lists it as dropped; add your reason.]
- **Lab unit converter.** [why: same, the plan gives no reason.]

## Set aside

- **Generic utilities** (regex tester, cron explainer, JWT decoder and the like). The plan says they are "low value now that AI covers them", so they stay as cheap extras at best, not projects.
- **Smaller tools** such as an HL7 v2 viewer, a FHIR validator, an NPI lookup, a CSV toolkit and a SQL-to-ER-diagram tool. They sit under "supporting tools, build after flagships". [why: add what made these supporting rather than flagship.]
- **Maybe later:** a webhook inspector, an in-browser SQL playground, a data-contract engine, an X12 837/835 viewer. [why: the plan gives no reason beyond "maybe later".]

## Planned, not built yet

Two flagships are designed but not built: **Query Lab** and a **terminology mapping assistant**. Both use AI, and both are drawn so the AI is never the source of truth. In Query Lab, every generated query is parsed, limited to `SELECT`, and checked against the supplied schema. In the mapper, the model can only choose from candidates retrieved from the code dataset, and a person confirms every row. They are on the list because they pass the test, and not built yet because I'd rather finish fewer things properly. [why: confirm this is the real reason for the wait.]

## What passing looks like

The apps that exist each pass in their own way. XrefCodes holds authoritative code data. Orvel and Ginkgo hold state and rules. tetherOps enforces rules on a real orchestration system. Sudoku Solver is a rule system you can watch work.
