# Kit tools

This directory contains the Python tools and tests maintained with the kit. Python 3.9+ is recommended for automation. The supplied implementation uses only the standard library. [Start the project](../../docs/wiki/method/setup.md) also works without Python. On request the agent can port the tools in this directory to another scripting language as a separate task. Run the commands from the kit root. The kit may be its own Git repository or a subfolder of a larger one; Git modes then see only changes inside the kit. Output is the same on Windows, macOS and Linux: paths use `/`, and characters a legacy console code page cannot show are replaced (JSON uses `\u` escapes). You can also use the [manual workflow](../../docs/wiki/method/scaling.md#choose-a-view).

Keep [project scripts](../README.md) in the parent directory in the language chosen when needed.

## Commands

Run `python3 scripts/tools/kit.py` (Windows: `py -3 scripts/tools/kit.py`, see [development](../../docs/wiki/development.md)) followed by a command below. Below, `kit.py <command>` means this command. Add `--json` for structured output or `--help` for syntax. Commands run locally and never execute queries or contact services. Only `init --apply` and `config --apply` write files.

| Command | Result |
| --- | --- |
| `doctor` | Read current setup, gaps and next action even with invalid settings |
| `init`, `init --apply` | Preview or apply missing directories and settings. Optionally restore missing starter pages from a trusted local copy |
| `index`, `index --year 2026` | Active cases or all cases opened in one year, newest first |
| `search "queue backlog" --limit 5` | Ranked Markdown and query files containing every literal term across their path and text, ignoring case. One excerpt per file. Templates and raw evidence excluded |
| `context <incident-id>` | State, next step, open hypotheses, questions, pending queries and related errors by ID or pattern key. A dated folder name or unique slug also works. Check `truncated` for omitted rows |
| `config`, `config --apply` | Preview derived labels or confirm updating `kit.json`. An unchanged file is left alone |
| `status` | Case totals, pending questions and results for active cases, follow-ups, recurring errors, review reminders and current tool labels |
| `check --quick` | Case consistency, register IDs, changed Markdown links in Git and a working copy data scan. Outside Git all links are checked |
| `check --changed` | Git changes including staging, unstaged edits and non-ignored new files. Checks affected records against global IDs. Broadens link checks after deletion or rename. Scans both changed working files and staged blobs |
| `check`, `check --full` | All checks on the working copy, including review dates, pages unreachable from the docs index, identical library queries and stale active cases |
| `scan` | Scan tracked and non-ignored new files in Git, or local files outside hidden directories without Git |
| `scan --staged` | Scan changed Git index contents with the staged settings, even when working files have since changed |

Use `status` to decide where to look. A query without verified status is marked `missing` if no matching export filename exists, or `review` if one does. An export alone never establishes coverage or verification. Dates use UTC. Pending items with no Due date are excluded from overdue counts.

## Setup and recovery

Start with `kit.py doctor --json`. It reads the [system](../../docs/wiki/overview.md#system), [choices](../../docs/wiki/decisions.md#setup-choices) and fixed local reference tables. It reports counts and capabilities without printing inventory names. A human must confirm the storage decision for this copy. The command cannot verify actual visibility, external permissions, source accuracy or SQL safety.

| Workspace | Meaning |
| --- | --- |
| NOT INITIALIZED | Starter records. Ask for the system or an alias. |
| PARTIAL | Resume missing system identity or private storage confirmation. |
| READY | Basic case work can begin. Check capability gaps before specific operations. |
| BLOCKED | Resolve unsafe paths, missing core pages, invalid settings, conflicting choices or declined storage. |

`RECORDED` means a recognized entry exists. Inspect the specific entry before use. Source access always needs a permissions review. Check the first nonempty line of the System section, the exact setup table and the [owner pages](../../docs/wiki/method/setup.md#add-or-update-a-component) for custom formats. Legacy free-text SQL rules need manual review or a per-engine table. Use `check --full` for broader consistency and data checks.

Run `kit.py init` first. Review `create`, `update`, `issues` and `missing_templates`. After agreement use the same command with `--apply`. It creates standard folders, fills missing settings and syncs labels. Repeating an unchanged plan writes nothing. Existing Markdown stays intact. A path conflict stops the plan. A filesystem error can interrupt a multi-file change. Review the current files and preview again before resuming.

For missing pages, prefer an equivalent local document. To restore known starters supply `init --templates <clean-kit-folder>` and inspect the proposed paths and source content before adding `--apply`. Use a trusted, unmodified local distribution of the same version. The version line alone cannot authenticate it. [Setup](modules/setup.py) restricts copying to listed missing Markdown paths and refuses linked targets. Other missing pages need manual review. No downloads, merges or upgrades run automatically.

## Configuration

Keep [kit.json](kit.json) beside [kit.py](kit.py). Missing files and omitted fields use defaults. Unknown keys, duplicates in JSON objects, invalid types and unsupported schema versions fail validation. Keep only non-sensitive preferences here.

During setup and after agreed tool or engine changes, the agent runs `kit.py config` to preview and `kit.py config --apply` to save the labels. The same commands work manually. The following tables supply the labels.

- Older [overview](../../docs/wiki/overview.md#tools) tables — Tool for Monitoring / logs and Databases. New projects link to the owner pages instead.
- [Monitoring](../../docs/wiki/monitoring.md#tools) — Tool in Tools and Dashboards.
- [Databases](../../docs/reference/databases.md) — Engine.

Use plain product labels separated by commas. Placeholders and Unknown are ignored. Matching is case-insensitive. Database names, hosts, applications and connections have no configuration fields. Keep custom search and data preferences in the same file. Sync appends new labels and preserves existing ones even when catalogs are partial or contain only placeholders. To retire a label, remove the approved catalog references first, then preview `config --remove-tool "<label>"` or `config --remove-engine "<label>"` and repeat with `--apply` after review. Active labels cannot be retired. The starter tables contain only placeholders, so both lists start empty.

`status` reads current labels directly. Full and changed checks flag additions. Doctor also flags retained labels missing from the catalogs. No background process watches edits.

| Setting | Default and meaning |
| --- | --- |
| `schema_version` | 1 |
| `monitoring_tools`, `database_engines` | Automatically populated lists of product labels |
| `search_folders` | Search all of `docs`, `incidents`, `queries` or select a nonempty subset. Validation and scanning retain their own scope |
| `automation.search_limit`, `automation.context_limit` | 12 files and 8 rows per group respectively. Each accepts 1–100 |
| `automation.stale_days` | 30 days since the last update or opening date. Accepts 1–36500 |
| `data_policy.flag_ip_addresses` | True for IPv4 detection |
| `data_policy.blocked_terms` | Empty list. Add public, case-insensitive literal markers for review. The terms rule excludes the settings file itself |

The [modules](modules/) handle file and Git access, configuration, case parsing, search, reporting, validation and scanning. Run `test_kit.py` with `-B` (`python3 -B scripts/tools/test_kit.py`, Windows `py -3 -B ...`) for [regression tests](test_kit.py) in disposable directories. Git is required for the tests and Git-specific modes. Link tests use a junction where Windows refuses symlinks (no Developer Mode), so every test runs; setup also refuses junctions.

## Data checks

The scanner flags common credential formats, private key headers, email addresses, phone and payment card patterns, home directories, IPv4 addresses and configured terms. Findings report paths, line numbers and rule names. Line zero flags a file that belongs outside version control. The scanner skips binary data containing null bytes and avoids following symlinks. Review skipped files, the staged patch and commit metadata manually. Pattern matching can miss sensitive data and flag harmless examples.

## Case documentation

The index displays the [documentation level](../../docs/wiki/method/incidents.md#documentation-levels) separately from severity. Existing headers without a level follow Standard resolution rules. A summary is required for Major and must agree with the README whenever present. Major cases also need populated timeline and hypothesis tables.

For resolved cases, the checker looks for verification in the Quick README or a separate Standard or Major solution. Explicitly leveled cases closed without verification need a closure note. Review the substance of the evidence and gaps manually.

## Interpreting checks

Read-only commands leave project files unchanged. Index reads case READMEs. Check also inspects project documentation, library links and query filenames. For matching local export filenames it checks the saved query header and flags untested queries for review. Neither command executes queries or reads the contents of case logs, outbox files or raw inbox files.

- Exit 0 means success. Reminders, missing optional templates and incomplete setup are advisory. Read the workspace field. A blocked doctor report returns 1, including for invalid settings. Exit 1 means findings or malformed case records. Invalid arguments, invalid settings outside doctor, unavailable Git state, a locked or read-only file (editor, sync client) and ambiguous case lookups return 2.
- Checks cover the [case header](../../docs/wiki/method/scaling.md#new-case-header), duplicate case, error, source and decision IDs in their registers, case query numbering, summary status, manual row conflicts, missing blocked-case reminders, unknown related error IDs and missing verification text for resolved cases.
- Link checks cover local inline Markdown file targets, their `#anchors` (GitHub-style heading anchors, numbered duplicates and `<a id>` tags; headings in code fences or HTML comments do not count), the `file.md#anchor` routes in the `AGENTS.md` task table (checked on every run, because a renamed heading breaks a route without changing `AGENTS.md`) and query library links for SQL, SPL, ES\|QL, KQL, LogQL, CloudWatch and Datadog extensions. Review custom formats, missing manual rows, private result coverage and evidence quality separately. The tool cannot decide whether a fix worked.
- For a due review, check the owning source before updating the dates. See [review dates](../../docs/wiki/method/source-reliability.md#review-dates).
