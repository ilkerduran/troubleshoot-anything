# Queries

Every query of the repository lives under a `queries/` folder with the same two branches, at the top level (the reusable library) and in every incident (case-specific queries):

| Branch | Holds | Library (top level) | Incident |
| --- | --- | --- | --- |
| `monitoring/` | Log, metric and trace queries for monitoring / observability tools (Splunk, Elastic, Loki, Kusto, CloudWatch, Datadog ...) | `queries/monitoring/<tool>/base/<topic>/`, `queries/monitoring/<tool>/templates/<topic>/` | `incidents/<YYYY>/<case>/queries/monitoring/NN_<title>.<ext>` |
| `sql/` | Database queries and scripts | `queries/sql/<database>/` | `incidents/<YYYY>/<case>/queries/sql/NN_<title>.sql` |

Library (top level):

```
queries/
  README.md                (this page)
  monitoring/
    README.md              (library index)
    <tool>/
      README.md            (data, fields, pitfalls)
      base/<topic>/
      templates/<topic>/
  sql/
    README.md              (read rule, index)
    <database>/
```

One incident (`logs/` sits beside `queries/`, not inside it):

```
incidents/YYYY/YYYY-MM-DD-<slug>/
  README.md
  queries/
    monitoring/
      01_errors_per_hour.spl
      03_error_timeline.spl
    sql/
      02_orders_by_status.sql
  logs/                    (git-ignored results)
    01_errors_per_hour.csv
    02_orders_by_status.csv
```

## Rules
- **Library first:** before writing a query, look in `queries/monitoring/<tool>/` or `queries/sql/<database>/` and adapt.
- **Create only the branch you use** in an incident (`queries/monitoring/` or `queries/sql/`), with its first query.
- **File names:** monitoring library `<snake_case_purpose>.<ext>` under `<tool>/base|templates/<topic>/`; SQL library `template-<purpose>.sql` for templates, `<purpose>.sql` for fixed scripts, under `<database>/`; incidents `NN_<snake_case_title>.<ext>`.
- **Time range and zone** are written in every header; a result is checked against them before it is used.
- **One numbering per incident** across both branches (`01` monitoring, `02` sql, `03` monitoring ...). The number is the handle in conversation (`<slug> 02`) and the stem of the result file: `logs/NN_<same stem>.<ext>`.
- **Promotion:** an incident query that proved reusable (a result has been seen, not tied to one case) is generalised and copied to the same branch of the library; the incident copy stays and notes where the library version lives.
- Headers and status: [monitoring queries](../docs/wiki/method/monitoring-queries.md#header-every-query-file), [SQL](../docs/wiki/method/sql-scripts.md#header-every-script). `untested` until a result has been seen, then `verified (YYYY-MM-DD)`.
- No results, real IDs or personal data in any query file.

Indexes: [monitoring library](monitoring/README.md), [SQL library](sql/README.md).
