# Monitoring query library (`queries/monitoring/`)

Reusable queries for monitoring and observability tools (logs, metrics, traces), one folder per tool. Rules, header format and how to add a tool: [monitoring queries](../../docs/wiki/method/monitoring-queries.md). Overview of all query folders: [queries](../README.md).

```
queries/monitoring/
  splunk/              # worked example (SPL, .spl)
    README.md          # where the data is, field conventions, pitfalls
    base/<topic>/      # base searches for dashboards and long investigations
    templates/<topic>/ # parameterised ad hoc queries
  <tool>/              # elastic, loki, kusto, cloudwatch, datadog ... same layout
```

## Rules
- Look here first; adapt, do not start from scratch.
- A query enters the library only when it is likely to be reused and a result has been seen: generalised (parameters instead of real IDs, hosts, dates), header filled in, row added to the matching index. One-off queries stay in the incident (`queries/monitoring/` of the incident).
- Status `untested` until a result has been seen; then `verified (YYYY-MM-DD)`, only with a result file.
- No sensitive data in queries or headers; results never go here.

## Index

Search by tool and purpose. See the [Splunk example](splunk/README.md). When the table grows, replace each group with a link to the tool README. Group its rows by topic and link large topics to their own README. Keep each query row in one index with kind, purpose and status.
| File | Kind | Purpose | Status |
| --- | --- | --- | --- |
| [splunk/templates/discovery/indexes_and_sourcetypes.spl](splunk/templates/discovery/indexes_and_sourcetypes.spl) | TEMPLATE | Where does data for a pattern live (index, sourcetype, host) | format example, untested |
| [splunk/templates/errors/error_count_vs_last_week.spl](splunk/templates/errors/error_count_vs_last_week.spl) | TEMPLATE | Error count per hour vs the same hour one week earlier | format example, untested |
| [splunk/templates/tracing/id_timeline.spl](splunk/templates/tracing/id_timeline.spl) | TEMPLATE | Chronological events of one request ID across components | format example, untested |
