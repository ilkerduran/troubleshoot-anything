# SQL and database scripts

Database queries and scripts live under `queries/sql/`, in the same shape as monitoring queries ([queries](../../../queries/README.md)):

| Location | Use |
| --- | --- |
| `queries/sql/<database>/` | Library: reusable reads (`template-<purpose>.sql`) and reference scripts, one folder per database (folder name = database name), one script per file |
| `incidents/<YYYY>/<case>/queries/sql/NN_<title>.sql` | Case-specific SQL; numbering shared with the incident's `queries/monitoring/` |

Wiki pages describe scripts and link to them; they do not embed long SQL. A case query that proved reusable is generalised (input block, no real IDs) and copied to the library; the incident copy stays.

## Read rule per engine
Investigation queries run against production databases that serve live traffic. A read must not block writers, and it must not run for ever.

| Engine | Rule for every read |
| --- | --- |
| SQL Server | `WITH (NOLOCK)` on every table after `FROM` / `JOIN`, including subqueries, CTE bodies and the `SELECT` part of `INSERT ... SELECT`. Not on `INSERT` / `UPDATE` / `DELETE` / `MERGE` targets, table variables, CTE names or derived tables. If a database runs with `READ_COMMITTED_SNAPSHOT` on, plain reads do not block writers either; the team may then drop the hint for that database (record it as a decision). |
| PostgreSQL, Oracle, MySQL (InnoDB) | Plain `SELECT` does not block writers (multi-version reads); no hint. |
| Any engine | Select only the columns you need (no `SELECT *` on tables with personal data); limit rows (`TOP` / `LIMIT`); filter on indexed columns; set a query timeout in the client; run heavy reads on a read replica or outside peak hours. |

Record your engine's rule in `queries/sql/README.md`, ideally with an audit script that checks every `.sql` file in `queries/sql/` and in the incidents (for SQL Server: a missing `NOLOCK` hint). Run it after every SQL change; a change is complete only when it reports 0 findings. A deliberate exception (a change target, the check inside a change script) is marked on its line with `-- nolock-exempt: <reason>` so the audit can skip it.

**Dirty reads:** `NOLOCK` can return uncommitted, missing or duplicated rows. A `NOLOCK` result is fine for investigation, never as the exact basis of a data change: the check inside a change script reads without the hint (see below).

## Header (every script)
Library script (`TEMPLATE` or `SCRIPT`):
```sql
-- TEMPLATE | <database> | <one-line purpose>
--   Engine : <SQL Server | PostgreSQL | ...>
--   Type   : READ | CHANGE
--   Input  : <parameter> = <meaning>          (templates only)
--   Source : <incident <slug> NN | SRC-NNN | own>
--   Changed: <what differs from the source, e.g. NOLOCK added>
--   Status : untested
```
Incident script (`CASE`):
```sql
-- CASE | <slug> | NN | <database> | <one-line purpose>
--   Engine : <SQL Server | PostgreSQL | ...>
--   Type   : READ | CHANGE
--   Time range: <e.g. 2027-01-05 00:00 to 06:00 UTC>.  Save result as: logs/NN_<title>.csv
--   Source : <library path it was adapted from | SRC-NNN | own>
--   Status : untested
```
`TEMPLATE` = a reusable read with an input block; `SCRIPT` = a fixed reference script (for example a change script kept for reuse); `CASE` = a script of one incident. **Status** is `untested` until someone has seen a result, then `verified (YYYY-MM-DD)` with the date the result was seen (same format for monitoring queries). Scripts are not executed from the repository unless a person states it.

## Templates
Scripts meant to be reused by changing an input block are named `template-<purpose>.sql` and keep all values in one block at the top (SQL Server syntax shown; use your engine's equivalent, for example `\set` in psql):
```sql
-- INPUT ---------------------------------------------------
DECLARE @Id   varchar(50) = '<id>';
DECLARE @From datetime    = '<yyyy-mm-dd>';   -- UTC
DECLARE @To   datetime    = '<yyyy-mm-dd>';   -- UTC, exclusive
-- ---------------------------------------------------------
```
Sample values are placeholders, never real IDs. Write the time zone of every date input and of the datetime columns in the result.

## Results
- The person runs the script and saves the result as `logs/NN_<same stem>.csv`, with column headers (from the query tool: save results with headers; from the command line, for example `sqlcmd ... -s"," -W`).
- State the row count and the time range when sharing a result; a result cut by a row limit says so.
- Results stay in the incident `logs/`; only redacted findings go into `README.md`.

## Change scripts
A script that changes data runs only with a person's approval and under the team's change process (change request, approval, time window, as the team requires). Rehearse it outside production first when a copy of the data exists. It contains, in this order:
1. **Check**: the `SELECT` that shows the rows to change and their count, **without** `NOLOCK`.
2. **Backup**: copy the affected rows to a backup table (`bak_<table>_<yyyyMMdd>_<slug>`) or export them to the incident `logs/`. Agree when the backup table is dropped; it may hold personal data.
3. **Change**: inside a transaction, compare the affected row count with the expected count and roll back if it differs.
4. **Verify**: the same check as step 1, now showing the new state.
5. **Rollback**: a separate script that restores from the backup, tested together with the change.

Production safety for steps 1 to 4:
- Stop on any error: SQL Server `SET XACT_ABORT ON;` (PostgreSQL and Oracle abort the transaction by default; in psql also set `\set ON_ERROR_STOP on`).
- Do not wait behind live traffic: set a lock timeout before the check and the change (SQL Server `SET LOCK_TIMEOUT 5000;`, PostgreSQL `SET lock_timeout = '5s';`). A timeout is a stop, not a retry loop: report it and agree a quieter window.
- Large changes run in batches (for example 1,000 to 5,000 rows per transaction, filtered on an indexed key) so locks stay short and the transaction log does not grow unchecked. Each batch keeps its own expected count; the total is compared at the end.

SQL Server shape of steps 3 and 4 (single batch):
```sql
SET XACT_ABORT ON;                    -- any error rolls back the whole transaction
SET LOCK_TIMEOUT 5000;                -- fail after 5 s instead of blocking live traffic
DECLARE @Expected int = <n>;          -- from step 1
BEGIN TRANSACTION;
UPDATE t SET t.<column> = <value>
FROM <schema>.<table> t               -- nolock-exempt: change target
WHERE <same filter as step 1>;
IF @@ROWCOUNT <> @Expected
BEGIN
    ROLLBACK TRANSACTION;
    THROW 50000, 'Row count differs from the expected count; rolled back.', 1;
END
COMMIT TRANSACTION;
-- Verify: run the step 1 check again.
```
Ask the author of an inherited change script before running it in production. Record every production change in the incident timeline (time, what, row counts, by whom, approved by whom).

## Never in a script
Credentials, connection strings with passwords, personal data, card data, real customer or transaction IDs (use the input block and placeholders).

## Related
- [queries/sql/README.md](../../../queries/sql/README.md), [queries](../../../queries/README.md), [Monitoring queries](monitoring-queries.md), [Data handling](data-handling.md), [Incidents](incidents.md)
