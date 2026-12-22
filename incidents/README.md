# Incidents (problem folders)

Create `incidents/YYYY/YYYY-MM-DD-<short-slug>/` on the first turn of a real incident. Copy only the [README template](_template/README.md) into it. Fill its [header](../docs/wiki/method/scaling.md#new-case-header) and choose a [documentation level](../docs/wiki/method/incidents.md#documentation-levels). Keep this folder if the level changes.

## Layout

| Add this item | When |
| --- | --- |
| [README.md](_template/README.md) | Always. Keep the state, impact and next action here. |
| [Problem.md](_template/Problem.md) | A separate summary is needed, or the case is Major. |
| [Open_Questions.md](_template/Open_Questions.md) | A question needs an answer from someone else. |
| [Solution.md](_template/Solution.md) | A Standard or Major case has a fix at closure. Quick cases record it in the README. |
| `queries/monitoring/` or `queries/sql/` | Create the relevant branch for its first saved query. Number across both branches. |
| `logs/` | Always: created empty together with the README, so the user can drop results and exports at once. Git ignores this directory. |
| `outbox/` | First local draft. Git ignores this directory. |

Link only to existing versioned files. Store each [query](../queries/README.md) as a file, for example `queries/monitoring/01_errors.spl` then `queries/sql/02_orders.sql`.

## Rules
- Year folder = year of the opening date; create it with the first incident of the year. An incident that runs into the next year stays where it was opened.
- Slug: kebab-case, no customer or person names.
- `README.md` is the source of truth; refresh "Current state and next step" when facts change. Update existing summaries only where affected.
- Query header and status rules: [monitoring queries](../docs/wiki/method/monitoring-queries.md#header-every-query-file), [SQL](../docs/wiki/method/sql-scripts.md#header-every-script). A query stays `untested` until its result has been seen.
- Hand queries to the person as `<slug> NN` with the time range; the result is saved as `logs/NN_<same stem>.<ext>`.
- `logs/`: read, never edit or delete; copy only redacted findings into `README.md`; never link to it from documentation.
- Statements are not facts: "stated by `<role>`", `Unverified` until confirmed.
- Every change during the incident goes into the `README.md` timeline at once (UTC time, change, by whom, approved by whom, result).
- Link every incident from its `docs/errors.md` entry (and back), from the manual index if maintained and from `docs/wiki/pending-work.md` while something waits.
- Closing: `resolved` (fix verified) or `closed` (without full verification, reason written); follow the [level-specific closing rules](../docs/wiki/method/incidents.md#closing-the-learnings-pass).

## Active incidents

Run `python3 scripts/tools/kit.py index` from the repository root for the current view. With on-demand views leave the tables below empty. The table instructions apply only to manual indexing.

Keep one row per open, investigating, blocked or mitigated case. Link directly to the case README. Update the row with each status change. Search by slug, key or component before opening details.

| Folder | Opened | Severity | Status | Pattern key | Errors entry |
| --- | --- | --- | --- | --- | --- |

## Year indexes

Run `python3 scripts/tools/kit.py index --year YYYY` with the opening year to include active and finished cases. The manual archive below covers only finished cases.

On resolution or closure move the row to `incidents/YYYY/README.md` using the opening year. Create it from the table below on first use and link it here, newest year first. Fix relative links when moving rows. On reopening move the row back to Active. Keep the timeline in the case. Existing year tables can stay inline until they grow.

### Year table template
| Folder | Opened | Severity | Status | Pattern key | Errors entry |
| --- | --- | --- | --- | --- | --- |
