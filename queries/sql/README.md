# SQL library (`queries/sql/`)

Reusable database queries and scripts, one folder per database (folder name = database name), one script per file. Case-specific SQL stays in the incident (`queries/sql/` of the incident). Rules and rationale: [SQL and database scripts](../../docs/wiki/method/sql-scripts.md). Overview of all query folders: [queries](../README.md).

## Rules for this repository
> Before writing SQL, confirm a read rule for every relevant [database engine](../../docs/reference/databases.md). Record the decision in [decisions](../../docs/wiki/decisions.md).

| Engine | Read rule |
| --- | --- |
| <engine> | <approved read rule> |

- Audit: `<script that checks the read rule in queries/sql/ and incidents/, e.g. scripts/Test-SqlReadRule.ps1>`; run it after every SQL change, 0 findings required.
- Header on every script; templates named `template-<purpose>.sql`; change scripts with check, backup, change, verify, rollback, and with stop on error, a lock timeout and batches for large changes ([change scripts](../../docs/wiki/method/sql-scripts.md#change-scripts)).
- No credentials, connection strings with passwords or personal data.

## Layout
| Folder | Database | Contents |
| --- | --- | --- |
| `_example/` | (format example of the kit) | [template-rows-by-status-per-day.sql](_example/template-rows-by-status-per-day.sql); delete or move once real scripts exist |
| `<db-orders>/` | <what it is> | <kinds of scripts> |

Create a folder when the first script for that database arrives. Link the database here. For a growing collection keep a topic table in its README with one linked row per script, purpose, read/change type and status. Search the relevant database before opening individual scripts.
