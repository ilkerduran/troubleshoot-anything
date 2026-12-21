# Scaling incident work

Use the same files for one contributor and a team. Keep changes local to a case whenever possible. The [parallel work rules](continuity.md#parallel-work) cover simultaneous edits, handovers and ID conflicts.

## What owns each fact

| Fact | Edit here | Other uses |
| --- | --- | --- |
| Status, severity, environment, timeline, current diagnosis and next action | Case README | Active and year views derive from this file. Keep any existing summary consistent. |
| Questions, answers and recipient roles | Case Open_Questions.md | Pending work points to the relevant case or question. |
| Query verification | Saved query header, backed by a result | Link to the query from the finding. Update any existing index rows after checking the result. |
| Verified fix and evidence | Quick README or Standard/Major Solution.md | Reference that evidence from summaries and reusable solutions. |
| Failure cause, recurrence count and stable ID | [Error register](../../errors.md) | Link to evidence from each occurrence. |
| Application dependencies and ownership | [Applications](../../reference/applications.md) | Link from architecture and case notes. |
| Project-wide blockers and next action | [Handoff](../handoff.md) | Leave unchanged for routine case updates. |

## New case header

Copy the [template](../../../incidents/_template/README.md). Fill the fields in the opening block before indexing. Use one unquoted token per field, in the form `key: value`. This small YAML subset supports letters, digits, hyphens, underscores, dots and slashes. Keep lists, free text, additional affected services and related IDs in the Markdown body. Use the existing `- Related:` line for linked ERR IDs.

| Field | Rule |
| --- | --- |
| id | `INC-YYYYMMDD-short-slug` from the opening date and folder slug. Check for an existing case first. Keep the ID stable after publication. |
| opened, updated | UTC dates in YYYY-MM-DD. Match the folder date and advance updated on substantive changes. |
| status | One of the [incident statuses](incidents.md#statuses). Keep any existing Problem.md in sync. |
| level | `quick`, `standard` or `major` per [documentation levels](incidents.md#documentation-levels). |
| severity | 1 through 4 per the local playbook, or Unknown. |
| environment, component | Primary catalog keys or Unknown. |
| pattern_key | Existing component/failure key or Unknown until identified. |

Headers without a level use Standard resolution rules. Older header formats stay supported ([changelog](../../../CHANGELOG.md#upgrading-an-existing-copy)).

## Choose a view

**On demand** is recommended for concurrent teams. From the kit root run `python3 scripts/tools/kit.py index` for all active cases or `python3 scripts/tools/kit.py index --year 2026` for all cases opened in that year (Windows: `py -3`). Output is Markdown with links relative to the kit root. Rerun after changing status or integrating work. No shared index edits or generated files are needed. An invalid case header stops the report to prevent partial results.

**Manual** works without Python. Follow the [active and year tables](../../../incidents/README.md#active-incidents). When changing to on-demand views, compare the report with existing rows and preserve any unique notes in the owning case. Retire manual rows only after review. Pick one convention per copy and record it in [decisions](../decisions.md). If none is recorded, check the case files before trusting a table.

## When to split a page

Split a section when unrelated edits repeatedly conflict or a lookup returns too many unrelated rows. Keep a short parent index with keys, links and scope. Move each record once, repair relative links and verify lookups before removing duplicates.

| Growing section | Partition |
| --- | --- |
| Known issues and reusable solutions | Component, then pattern key |
| Applications | One detail page per application under `docs/reference/applications/` |
| Servers | Environment, then host group under `docs/reference/servers/` |
| Sources | Kind of source, keeping permissions and stable IDs in the register |
| Decisions and investigations | Separate detail files linked by permanent ID |
| Completed pending items and log history | Completion year, with year links on the original page |
| Queries | Tool or database, then topic as in the [library](../../../queries/README.md) |

Keep the review dates with the owning row. A [review reminder](source-reliability.md#review-dates) prompts revalidation. It never changes a fact automatically.
