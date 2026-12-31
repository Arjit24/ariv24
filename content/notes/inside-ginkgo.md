---
title: Inside Ginkgo: file tools with no server to upload to
summary: How one core of pure functions serves a web app, an offline file, a command line and AI agents, without a single file leaving the device.
site: Ginkgo
tags: JavaScript, Privacy, Offline, MCP
status: published
published: 2026-12-18
position: 6
---
Most people who need to merge two PDFs, turn a CSV into JSON or check what a JWT says do the same thing: search for an online tool, upload the file, download the result. The file has now been on a stranger's server, for a job a laptop could do in a few milliseconds.

Ginkgo is a set of everyday tools for files and data that run on the device instead: PDF, images, Excel, CSV and JSON, SQL, text, colour, passwords and developer tools. Its promise is simple to state and easy to check: **files are never uploaded, because there is no server to upload them to.** This note explains how that promise shapes the build, and how the same tools also reach the command line and AI agents.

## The problem and the constraints

The promise sets most of the design on its own.

- **No server-side code at all.** The website is static files. There is no upload endpoint, no database and no temporary storage, so there is nothing to clean up and nothing to leak.
- **No third-party requests.** No analytics, no CDNs, no external fonts. A strict Content Security Policy (`default-src 'self'; connect-src 'self'`) makes this a rule the browser enforces, not a promise, and anyone can check it in the browser's developer tools.
- **It works offline.** Once loaded, the site works without internet, and it can be installed as an app or downloaded as a single HTML file.
- **Nobody should need to type a command.** Typed commands exist for people who like them, but every tool works with clicks, drag and drop and previews.
- **Agents should be able to use it too,** on the user's own machine, without handing the files to a model provider.

## One core, five ways in

The rule that holds the project together: **tool logic never touches the page.** Each tool is a pure function, `run(inputs, params, ctx)`, with a manifest that describes it: its id, its area, what type of input it takes, what type it returns, and its options as a small subset of JSON Schema.

Everything else is generated from those manifests or calls the same functions: the tool pages, the flow engine, the command line, the MCP server for AI agents, and the tools registered for agents in the browser.

<figure class="diagram">
<svg viewBox="0 0 560 250" role="img" aria-label="One core of tools with manifests is used by five front ends: the web app, flows, the kit command line, the MCP server and WebMCP in the browser.">
  <defs><marker id="arrow-g1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <rect class="box" x="0" y="0" width="104" height="64" rx="10"/>
  <text class="label" x="52" y="28" text-anchor="middle">Web app</text>
  <text class="label mono" x="52" y="46" text-anchor="middle">tool pages</text>
  <rect class="box" x="114" y="0" width="104" height="64" rx="10"/>
  <text class="label" x="166" y="28" text-anchor="middle">Flows</text>
  <text class="label mono" x="166" y="46" text-anchor="middle">a | b | c</text>
  <rect class="box" x="228" y="0" width="104" height="64" rx="10"/>
  <text class="label" x="280" y="28" text-anchor="middle">kit</text>
  <text class="label mono" x="280" y="46" text-anchor="middle">command line</text>
  <rect class="box" x="342" y="0" width="104" height="64" rx="10"/>
  <text class="label" x="394" y="28" text-anchor="middle">MCP server</text>
  <text class="label mono" x="394" y="46" text-anchor="middle">local, stdio</text>
  <rect class="box" x="456" y="0" width="104" height="64" rx="10"/>
  <text class="label" x="508" y="28" text-anchor="middle">WebMCP</text>
  <text class="label mono" x="508" y="46" text-anchor="middle">in the browser</text>
  <path class="edge" d="M52 64 200 124" marker-end="url(#arrow-g1)"/>
  <path class="edge" d="M166 64 240 124" marker-end="url(#arrow-g1)"/>
  <path class="edge" d="M280 64V124" marker-end="url(#arrow-g1)"/>
  <path class="edge" d="M394 64 320 124" marker-end="url(#arrow-g1)"/>
  <path class="edge" d="M508 64 360 124" marker-end="url(#arrow-g1)"/>
  <rect class="box accent" x="120" y="126" width="320" height="64" rx="10"/>
  <text class="label" x="280" y="152" text-anchor="middle">Core: pure functions + manifests</text>
  <text class="label mono" x="280" y="172" text-anchor="middle">run(inputs, params, ctx) · no DOM</text>
  <path class="edge dash" d="M280 190V214" marker-end="url(#arrow-g1)"/>
  <rect class="box ghost" x="120" y="216" width="320" height="34" rx="10"/>
  <text class="label small" x="280" y="238" text-anchor="middle">ctx.services: canvas, codecs, pdf.js, where there is a browser</text>
</svg>
<figcaption>Five front ends, one set of tools. Anything that needs a browser comes in through ctx, so the core runs in Node too.</figcaption>
</figure>

Anything that needs a browser, such as opening a WebP picture with the browser's own codecs or drawing a PDF page, is handed to the tool through `ctx.services`. Without it, as in the command line or the tests, a tool falls back to pure JavaScript or says the format isn't supported there. That is how all but three of the tools run in both the browser and Node. Those three need a browser by nature: PDF to images (it draws pages), PDF redaction (it redraws pages) and the screen recorder.

Adding a tool is four steps: the core function and manifest, one import line, a page for it, and a test with a sample file. Simple text-in, text-out tools share one page pattern, so their page is about 15 lines of labels.

## Flows: tools as Unix pipes

The feature that makes Ginkgo more than a list of tools is the flow: tools chained like Unix pipes, each working on what the one before made.

```
data csv-clean | data csv-json
echo "Crème Brûlée" | text transform slug | security hash md5
```

Nobody has to learn that syntax. On the Flow page each step is a sentence with blanks to fill in, added from buttons or by writing what you want ("only rows where amount is more than 100, then draw a chart"). The writing is matched with word rules on the device, not an AI, and it says what it left out. Steps are checked on one file first, then run on all of them, and the results download as one zip.

A step can also put many files into one: clean every shop's CSV, merge them, then total the result. If one of the files can't be used, nothing is put together, so a total never silently misses a file.

**Show as a command** gives any flow as a single line, and that line works in the command line, where `kit 'sql format | sql case --keywords upper' models/ -o fixed/` formats every `.sql` file in a folder.

Types make this safe. Every manifest says what goes in and what comes out (`csv → json`, `image → pdf`, `pdf → zip`), so a flow that feeds a PDF into a JSON tool is refused before anything runs, and an error names the step that failed: `Step 2 (data.csv-json): …`. Errors are structured as a code, a message and a hint, so an agent can read them and recover on its own.

The feature's name took three tries. It shipped as *Pipe*, which suits programmers and puzzles everyone else; it became *Workflow*, which sounded heavier than it is; and it settled on *Flow*. The MCP tool kept its old names (`run_pipeline`, `run_workflow`) as aliases of `run_flow`, so nothing that already used it broke.

## Writing it with almost no dependencies

The project has no npm dependencies. Two libraries are vendored, because writing them again would be unreasonable: pdf-lib makes every PDF, and pdf.js draws pages. Everything else is Ginkgo's own code, usually because a library would have broken one of the constraints:

- **SQL on CSV** runs on its own SELECT engine: joins, GROUP BY and HAVING, UNION, CASE, aggregates and common functions, subqueries and WITH, over up to 8 files, with its answers checked against SQLite. Window functions aren't supported yet.
- **The function grapher** has its own formula parser, because the Content Security Policy forbids `eval`. It handles implicit multiplication (`2x`, `3sin(x)`), absolute values and unicode operators.
- **The QR code generator** is a hand-written encoder: versions 1 to 40, all four error-correction levels, Reed–Solomon codes and all 8 masks with penalty scoring. Every version was filled to capacity at every level and checked to decode correctly.
- **Excel files** are opened by its own reader, so every CSV tool takes a workbook too, and SQL sees a table per sheet.
- **Zip files** are written by a small writer of its own, and **PNG and JPEG** are read and written in pure JavaScript so image tools work in Node.

The SQL tools share one forgiving lexer that accepts any dialect, comments and Jinja, and never throws. The dialect changer covers PostgreSQL, MySQL, SQL Server, SQLite, Snowflake, BigQuery and Oracle, and it marks what it can't translate with a `-- check` comment rather than guessing.

## Saving an agent's tokens

The MCP server is there so an agent can hand work to Ginkgo instead of doing it in its own context. Converting, cleaning or querying a file costs nothing on the machine, while every character an agent reads or writes costs tokens. The server's opening instructions say so: prefer the tools to doing the work yourself, and pass files by path, never by their contents. Six choices keep the cost down.

1. **A short tool list.** An agent pays for every tool description before it does anything. With one MCP tool for everything that runs in Node, the list is about 87,300 characters, roughly 21,800 tokens. The default server lists only `find_tools`, `tool_help`, `run_flow` and four session tools, about 6,400 characters or 1,600 tokens. The rest are looked up when needed. `--full` lists them all, and their names work in either mode.
2. **Look up only what's needed.** `find_tools` returns a one-line index, *name · what it does · input → output*, narrowed by a query or an area. A search for "csv" lists every match in about 1,600 characters. `tool_help` then shows one tool's options and examples.
3. **Files go in by path.** Inputs are typed `text` or a local `path`, so a file's contents never pass through the model on the way in.
4. **Large results stay on disk.** A result up to 4,000 characters comes back inline. A longer one, or a PDF or image, is saved next to the input (`people.csv` becomes `people.out.json`, never replacing a file), and the agent gets the path, the size and a short summary: row count and columns for a CSV, item count and keys for JSON, and the first five lines. Converting a 5,000-row CSV of 254 KB to JSON made a 648 KB file; the agent's reply was 314 characters. `inline: true` returns a whole result when the agent really must read it, and the option's description warns that this costs context.
5. **One call for a chain or a folder.** A flow runs all its steps in one call, so results in between never reach the model. Given a folder, `run_flow` runs on every file and replies with one line of totals and one line per file, failures first, at most 100 lines.
6. **Errors an agent can act on.** Every error has a code, a message and a hint, such as *Pass overwrite: true to replace it, or choose another output_path*, so a mistake costs one corrected call rather than a round of guessing.

<figure class="diagram">
<svg viewBox="0 0 560 196" role="img" aria-label="An agent calls run_flow with a local file path. The flow runs on the machine. A small result comes back inline; a large one is saved next to the input and the agent receives the path and a summary of about 100 tokens.">
  <defs><marker id="arrow-g2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
  <rect class="box" x="0" y="66" width="130" height="64" rx="10"/>
  <text class="label" x="65" y="94" text-anchor="middle">AI agent</text>
  <text class="label mono" x="65" y="112" text-anchor="middle">run_flow</text>
  <path class="edge" d="M130 98H180" marker-end="url(#arrow-g2)"/>
  <text class="label small muted" x="155" y="88" text-anchor="middle">a path</text>
  <rect class="box accent" x="184" y="66" width="150" height="64" rx="10"/>
  <text class="label" x="259" y="94" text-anchor="middle">Ginkgo, locally</text>
  <text class="label mono" x="259" y="112" text-anchor="middle">people.csv</text>
  <path class="edge" d="M334 84 400 34" marker-end="url(#arrow-g2)"/>
  <path class="edge" d="M334 112 400 162" marker-end="url(#arrow-g2)"/>
  <rect class="box ok" x="404" y="0" width="156" height="64" rx="10"/>
  <text class="label" x="482" y="28" text-anchor="middle">≤ 4,000 characters</text>
  <text class="label mono" x="482" y="46" text-anchor="middle">returned inline</text>
  <rect class="box ok" x="404" y="132" width="156" height="64" rx="10"/>
  <text class="label" x="482" y="160" text-anchor="middle">Larger, or binary</text>
  <text class="label mono" x="482" y="178" text-anchor="middle">path + short summary</text>
</svg>
<figcaption>The file never passes through the model. The agent sees a path and a summary.</figcaption>
</figure>

The token figures are estimates at about four characters per token; the exact count depends on the model.

To hand work between a person and an agent, or from one conversation to the next, the web app, the command line and the MCP server share one session format, `.otk-session.json`. It keeps each tool's options and any typed text (capped at 200,000 characters per input), the flow, file *names* or paths, a note and the last 50 agent steps. It never keeps file contents, or text given to the redactor, the hash tool or the JWT decoder. Every MCP call is recorded in the active session, so a new conversation can call `session_open` and pick up where the last one stopped instead of being told again.

In the browser, Ginkgo also registers four tools through WebMCP, an experimental browser API for agents, so an agent working in the page can list tools, see which files the person dropped, and run tools or flows on them.

## What was hard

### Redaction that really redacts

A black box drawn over text in a PDF hides nothing: the text is still underneath, for anyone to select and copy. Ginkgo's redaction redraws every page that has something to hide as a picture, with the boxes painted into the pixels, and copies the other pages untouched so they keep their text. The new document leaves out the original's title, author, bookmarks and form fields.

The hard part was where to put the boxes. pdf.js reports the width of a run of text, not of each letter, and splitting a run's width evenly between its letters left the last letter of a match uncovered. Boxes are now measured with the run's own font and padded generously. After making the PDF, the page searches the new file for the redacted words again and reports whether they can still be found.

### Offline, really offline

The hosted site uses a service worker that is cache-first for everything, the page included, so a page never mixes two versions. A new version downloads in the background. A page that was only just opened switches to it by itself; one that's in use is left alone and offers a reload, so nobody loses their work. pdf.js's fonts and decoders, about 4 MB, are cached the first time they are used rather than up front.

The single-file download was harder. `offline.html` holds the whole app in one file of about 4.5 MB, PDF tools included, and runs from `file://`. Every module is stored as text and turned into a `blob:` URL at start-up, and the font is a `data:` URL. Chrome starts no workers from `file://`, so pdf.js runs on the page's own thread there. The file has its own Content Security Policy that allows only its own script and style, by hash, so it cannot reach the network at all. That policy also meant the server must send this one file *without* the site's policy: two policies combine, and together they blocked the file's start-up script.

### A design that stayed out of the way

The look changed twice in the first days. It started as a retro terminal, became Swiss editorial (black type, heavy rules, a strict grid), and a Bauhaus theme was tried and dropped. Each of the nine areas got its own colour, which then ruled out the user-selectable accent colour: every accent clashed with one of the areas, so the accent became a neutral grey. Headings are set in JetBrains Mono and text in IBM Plex Sans, both bundled with the app.

## Numbers

| What | Number |
| --- | --- |
| Tools that need a browser | 3; the rest also run in Node (CLI, MCP) |
| npm dependencies | 0 (pdf-lib and pdf.js vendored) |
| Automated tests | 390, about 8 seconds |
| MCP tool list | ~1,600 tokens, down from ~21,800 |
| Reply after converting a 5,000-row CSV to JSON | 314 characters, for a 648 KB result |
| `offline.html` | about 4.5 MB, PDF tools included |
| First build | 9 days, 99 commits |

## What's next

- **Describe it in your own words, everywhere.** The Flow page already turns a sentence into steps. The workspace search should do the same, so typing "make this PDF smaller" suggests the right tool. It stays on the device: an online AI is ruled out, because it would break the promise.
- **More tools in batches:** OCR, zip create and extract, video frames.
- **The command line and MCP server as installable packages,** and browser tests that check `offline.html` from `file://` on every change.
- **Measured results:** first-load size, Lighthouse scores, and the time to merge a 100 MB PDF.
