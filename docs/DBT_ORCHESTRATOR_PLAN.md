# dbt Orchestrator for Snowflake — Project Plan

> Standalone project. Drop this file in the new repo root as `PROJECT_PLAN.md` and tell Claude Code:
> "Read PROJECT_PLAN.md and start with Phase 1." Copy the **Conventions** section into `CLAUDE.md`.
>
> It is showcased on the portfolio hub (ariv24.com, repo `Arjit24/ariv24`) but shares no code with it.
> The hub only gets a project page, screenshots and (later) a browser-only demo.

---

## 1. What it is

A visual DAG builder plus trigger-and-monitor UI for dbt jobs that run **inside Snowflake**. Users draw a
graph of dbt commands, the tool generates real Snowflake task graphs, deploys them, runs them on demand and
shows history, failures and cost.

It lives inside the user's Snowflake account (Streamlit in Snowflake, later a Native App). No credentials
leave Snowflake and there is no external server.

**Who it's for:** data teams already running dbt on Snowflake who want orchestration without Airflow /
dbt Cloud, and a visible, reviewable definition of their job graphs.

## 2. Platform context — VERIFY against current Snowflake docs before building

Everything in this section came from memory of Snowflake's dbt-on-Snowflake and Tasks docs. Confirm each
point (and the exact syntax) in Phase 0 and correct this file.

- dbt projects are deployed as a schema-level **DBT PROJECT** object and run with
  `EXECUTE DBT PROJECT <db>.<schema>.<project> ARGS = '<dbt command and flags>'`.
- Tasks that run `EXECUTE DBT PROJECT` must live in the **same database and schema** as the dbt project
  object and must use a **user-managed warehouse** (serverless tasks are not supported for this).
- Task graphs: a root task has the `SCHEDULE`; child tasks use `AFTER <parent>[, <parent> ...]`; a
  **finalizer** task (`FINALIZE = <root>`) runs once after the graph finishes, success or failure.
- New tasks are created **suspended**. `SYSTEM$TASK_DEPENDENTS_ENABLE('<root>')` resumes the whole graph.
  The root must be suspended to alter children.
- `EXECUTE TASK <root>` triggers a manual run of the graph.
- Per-run parameters: graph-level `CONFIG` JSON on the root task, read in tasks with
  `SYSTEM$GET_TASK_GRAPH_CONFIG('<key>')`. Check whether `EXECUTE TASK` can override it per run; if not,
  use a parameters table keyed by run.
- Useful task parameters: `SUSPEND_TASK_AFTER_NUM_FAILURES`, `TASK_AUTO_RETRY_ATTEMPTS`,
  `USER_TASK_TIMEOUT_MS`, `ALLOW_OVERLAPPING_EXECUTION` (root only).
- Monitoring sources: `INFORMATION_SCHEMA.TASK_HISTORY()` (recent, low latency),
  `SNOWFLAKE.ACCOUNT_USAGE.TASK_HISTORY`, `COMPLETE_TASK_GRAPHS`, `CURRENT_TASK_GRAPHS` (ACCOUNT_USAGE has
  latency of up to ~45 min).
- Cost sources: `SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY`, `QUERY_HISTORY`, and
  `QUERY_ATTRIBUTION_HISTORY` (per-query credits) if available on the account.
- dbt output for a run: check where `EXECUTE DBT PROJECT` puts logs / `run_results.json` (query result,
  output files, or a function to retrieve them).
- Alerts: email via a **notification integration** + `SYSTEM$SEND_EMAIL`, called from the finalizer.
- Concurrency: when parallel branches run the same dbt project at the same time, Snowflake recommends
  disabling writeback of artifacts (`WRITEBACK = FALSE` or equivalent); confirm the current option name.
- Limits to confirm: max tasks per graph, max predecessors/children per task, name length rules.

Snowflake already offers scheduling and a task graph view. **This tool must add value on top** (sections 3
and 6), not re-implement cron.

## 3. Features (differentiators)

1. **Visual DAG editor.** Node = one `EXECUTE DBT PROJECT` call: command (`run` / `test` / `build` /
   `seed` / `snapshot`), `--select`, `--exclude`, `--target`, `--vars`, `--full-refresh`. Edges =
   dependencies.
2. **Validation** before anything touches Snowflake (see 6.2).
3. **Generates real Snowflake objects:** root task with schedule, child tasks with `AFTER`, optional
   finalizer for alerting. **Preview the generated SQL and a diff against what is deployed**, then deploy.
4. **Trigger:** run now, run with per-run vars, run a single branch (generate a temporary sub-graph or run
   the branch's tasks via a one-off graph — decide in Phase 0).
5. **Monitor:** run history per DAG and per node (status, duration, error); drill into dbt output for
   failed nodes.
6. **Alerts:** failure email through the finalizer task.
7. **Cost visibility:** credits / runtime per run and per node over time.
8. **Drift detection:** stored DAG definition vs tasks actually deployed (`SHOW TASKS` + `DESCRIBE TASK`).
9. **Governance:** Snowflake RBAC decides who can view, edit, deploy, resume. Audit log of every change.
10. **Optional AI (last):** "explain this failure" from dbt logs, "suggest a DAG" from `manifest.json`.
    Output goes through the same validator; a human approves. AI is never the source of truth.

## 4. Architecture

**A (build this): Streamlit in Snowflake**
- Streamlit app for the UI.
- A Python package `dagcore` (pure Python, no Snowflake imports): DAG model, validator, SQL generator,
  diff. Fully unit-tested locally.
- Stored procedures (Python, owner's rights) that run the generated SQL: deploy, suspend/resume, trigger,
  drop. The Streamlit app calls them, so app users never need direct `CREATE TASK` privileges.
- Metadata schema (e.g. `ORCH_META`): DAG definitions (versioned), deployments, audit log, run
  parameters.

**B (after A works): Snowflake Native App** packaging of A for one-click install.

**C (avoid): external web app holding Snowflake credentials.** A later web version may talk to Snowflake
only via OAuth or key-pair auth with a least-privilege role, never stored passwords, reusing `dagcore`.

## 5. Repo layout

```
dbt-orchestrator/
├── CLAUDE.md
├── PROJECT_PLAN.md
├── pyproject.toml
├── src/dagcore/            # pure Python, no Snowflake dependency
│   ├── model.py            # Dag, Node, Edge, Schedule (pydantic)
│   ├── validate.py         # returns a list of typed errors, never raises for user input
│   ├── sqlgen.py           # Dag -> ordered list of SQL statements
│   ├── diff.py             # desired vs deployed
│   └── serialize.py        # YAML <-> Dag
├── app/                    # Streamlit in Snowflake
│   ├── streamlit_app.py
│   ├── pages/              # editor, preview/deploy, runs, cost, drift, audit
│   └── environment.yml
├── snowflake/
│   ├── setup.sql           # roles, metadata schema, tables, notification integration
│   ├── procedures/         # deploy, trigger, suspend, drop (Python stored procs)
│   └── teardown.sql
├── tests/
│   ├── unit/               # validator + sqlgen + diff
│   ├── golden/             # YAML input -> expected .sql output
│   └── integration/        # against a real test account, opt-in via env var
├── examples/
│   └── jaffle_shop.dag.yml
└── demo/                   # browser-only builder for the hub (Phase 6)
```

## 6. Core design

### 6.1 DAG definition (YAML, stored in a table and/or git)

```yaml
name: nightly_core
database: ANALYTICS
schema: DBT
project: JAFFLE_SHOP          # DBT PROJECT object in the same db/schema
warehouse: TRANSFORM_WH
schedule: "USING CRON 0 6 * * * UTC"
alerts:
  on_failure: [data-team@example.com]
nodes:
  - id: seed
    command: seed
  - id: staging
    command: build
    select: "tag:staging"
    after: [seed]
  - id: marts
    command: build
    select: "tag:marts"
    after: [staging]
    vars: {run_date: "{{ run.config.run_date }}"}
  - id: tests
    command: test
    select: "tag:critical"
    after: [marts]
```

### 6.2 Validation rules (`dagcore.validate`)

- Graph is acyclic; exactly one root (or auto-create a no-op root when there are several sources).
- Node ids unique, map to valid Snowflake identifiers; generated task names fit length limits.
- All `after` references exist.
- Command is in the allowed set; flags are allow-listed (no arbitrary strings appended to `ARGS`);
  select/exclude/vars are escaped for single-quoted SQL.
- Database/schema match the dbt project object; warehouse is set (no serverless).
- Schedule is a valid CRON or interval expression.
- Size limits (tasks per graph, predecessors per task) per Snowflake limits.
- Warn when parallel branches run the same project (writeback / concurrency rule).

### 6.3 SQL generation (`dagcore.sqlgen`)

Deterministic, stable ordering (topological, then by id), so golden files are reproducible. Roughly:

```sql
ALTER TASK IF EXISTS ANALYTICS.DBT.NIGHTLY_CORE__ROOT SUSPEND;

CREATE OR ALTER TASK ANALYTICS.DBT.NIGHTLY_CORE__SEED
  WAREHOUSE = TRANSFORM_WH
  SCHEDULE = 'USING CRON 0 6 * * * UTC'
  AS EXECUTE DBT PROJECT ANALYTICS.DBT.JAFFLE_SHOP ARGS = 'seed';

CREATE OR ALTER TASK ANALYTICS.DBT.NIGHTLY_CORE__STAGING
  WAREHOUSE = TRANSFORM_WH
  AFTER ANALYTICS.DBT.NIGHTLY_CORE__SEED
  AS EXECUTE DBT PROJECT ANALYTICS.DBT.JAFFLE_SHOP ARGS = 'build --select tag:staging';

-- ... more children ...

CREATE OR ALTER TASK ANALYTICS.DBT.NIGHTLY_CORE__FINALIZER
  WAREHOUSE = TRANSFORM_WH
  FINALIZE = ANALYTICS.DBT.NIGHTLY_CORE__SEED
  AS CALL ORCH_META.NOTIFY_ON_FAILURE('NIGHTLY_CORE');

SELECT SYSTEM$TASK_DEPENDENTS_ENABLE('ANALYTICS.DBT.NIGHTLY_CORE__SEED');
```

Plus generators for: drop (removed nodes), suspend/resume, manual trigger. Syntax above is illustrative;
match it to the verified docs in Phase 0.

### 6.4 Deploy flow

Validate → generate → diff against deployed (`SHOW TASKS IN SCHEMA` + `DESCRIBE TASK`) → show SQL + diff
→ user confirms → stored procedure runs statements in order (suspend root, create/alter, drop removed,
re-enable) → write deployment + audit rows. On error: stop, report the failing statement, leave the graph
suspended.

## 7. Build order

**Phase 0 — Verify (half a day)**
- Personal Snowflake trial/account (never a company account or data). Deploy jaffle_shop as a DBT PROJECT.
- Confirm every point in section 2 by hand; fix this file.

**Phase 1 — `dagcore` (no Snowflake needed)**
- Model, YAML (de)serialization, validator, SQL generator, diff.
- Unit tests + golden-file tests (`tests/golden/*.dag.yml` → `*.sql`); `--update-golden` flag.

**Phase 2 — Snowflake setup + procedures**
- `setup.sql`: roles (`ORCH_ADMIN`, `ORCH_OPERATOR`, `ORCH_VIEWER`), metadata schema and tables.
- Stored procedures for deploy / trigger / suspend / drop that use `dagcore` (uploaded to a stage).
- Opt-in integration test: deploy example DAG, trigger, poll history, drop everything.

**Phase 3 — Streamlit app (MVP)**
- Editor (form-based node list + graph render first; drag-and-drop canvas later via a component),
  preview/diff, deploy, run now, run history.

**Phase 4 — Ops features**
- Finalizer alerts, cost view, drift detection, audit log page, run with parameters, run a branch.

**Phase 5 — Optional AI**
- Failure explanation, DAG suggestion from manifest; validator-gated, human-approved.

**Phase 6 — Showcase**
- Browser-only demo (static HTML/JS, mock data) that builds a DAG and outputs the SQL, labelled
  "preview only". It will be hosted on ariv24.com.
- 1–2 min demo video/GIF on a personal account with jaffle_shop; screenshots of editor, SQL preview, run
  history, cost view.
- Architecture diagram + "How I built it" write-up for the hub.

**Phase 7 — Native App (optional)** packaging, and decide on a connected web version.

## 8. Tests

- Unit: every validation rule (cycles, missing parent, bad identifiers, missing warehouse, cross-schema,
  disallowed flags, quoting/escaping of select and vars).
- Golden files for generated SQL, including finalizer, multi-parent nodes, removed nodes.
- Diff: added / changed / removed tasks.
- Integration (opt-in, `SNOWFLAKE_TEST=1`): full deploy → run → history → teardown.
- Failure cases: concurrent runs of the same project, a failing dbt test mid-graph, finalizer alerting.

## 9. Conventions (copy into CLAUDE.md)

- Python 3.11+ (match the Snowpark/Streamlit-in-Snowflake runtime), `ruff` lint + format, `pytest`.
- `dagcore` has no Snowflake imports; all SQL is generated, never hand-concatenated in the UI.
- Every user-supplied string that ends up in SQL goes through one escaping function, with tests.
- Generated SQL is always shown before it runs; deploys are explicit and audited.
- No credentials in the repo; integration tests read connection settings from env vars.
- Personal account and public sample data only (jaffle_shop). Never company accounts or data.
- Pin dependencies; keep the Streamlit environment minimal.
- Small, meaningful commits.

## 10. Open questions

- [ ] Personal Snowflake account: edition and region (some features differ by edition)?
- [ ] Streamlit in Snowflake only, or Native App packaging too?
- [ ] DAG definitions stored in a table, in git, or both (and which is the source of truth)?
- [ ] Drag-and-drop canvas: which Streamlit component, or keep a form + rendered graph?
- [ ] How to run a single branch: temporary graph vs other mechanism?
- [ ] Where dbt logs / run_results are retrieved from after `EXECUTE DBT PROJECT`.
