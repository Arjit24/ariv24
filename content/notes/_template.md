---
# Files starting with _ are skipped by import_notes. Copy this one to start a note.
# Run: docker compose run --rm web python manage.py import_notes
title: Note title
summary: One line, shown in lists and link previews.
# slug defaults to the file name
site: Project name
tags: Comma, Separated
# draft (hidden) | upcoming (listed as Soon) | published
status: draft
position: 0
# published: 2026-11-10
---
Opening paragraph: the problem, in plain terms.

## A section

Markdown, tables and footnotes work. Raw HTML is allowed, which is how diagrams are drawn:

<figure class="diagram">
<svg viewBox="0 0 560 120" role="img" aria-label="Files flow into the database, then to the page">
  <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <rect class="box" x="0" y="30" width="150" height="60" rx="10"/>
  <text class="label" x="75" y="65" text-anchor="middle">Markdown file</text>
  <path class="edge" d="M150 60H200" marker-end="url(#arrow)"/>
  <rect class="box accent" x="205" y="30" width="150" height="60" rx="10"/>
  <text class="label" x="280" y="58" text-anchor="middle">import_notes</text>
  <text class="label mono" x="280" y="76" text-anchor="middle">content/notes/*.md</text>
  <path class="edge dash" d="M355 60H405" marker-end="url(#arrow)"/>
  <rect class="box ok" x="410" y="30" width="150" height="60" rx="10"/>
  <text class="label" x="485" y="65" text-anchor="middle">/notes/&lt;slug&gt;/</text>
</svg>
<figcaption>Shapes: box, box accent, box ok, box ghost. Lines: edge, edge dash, edge accent.</figcaption>
</figure>

<div class="callout" markdown="1">
A callout for an aside or a key takeaway.
</div>
