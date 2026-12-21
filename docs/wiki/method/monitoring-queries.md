# Monitoring queries (Splunk and other monitoring / log tools)

Monitoring and observability tools (logs, metrics, traces) are where most evidence comes from. The kit is tool-neutral: every query lives under a `queries/` folder with two branches, `monitoring/` and `sql/`, in the same shape at the top level (the library) and inside every incident ([queries](../../../queries/README.md)). In the library each monitoring tool gets its own folder under `queries/monitoring/`, and the same rules apply to all of them. Splunk is the worked example because its query language (SPL) is widely used; any other tool is added the same way. SQL has its own page: [SQL and database scripts](sql-scripts.md).

## Where queries live
| Location | Use |
| --- | --- |
| `queries/monitoring/<tool>/base/<topic>/` | Base searches: heavy parsing once, aggregated, meant to be filtered or post-processed (dashboards, long investigations) |
| `queries/monitoring/<tool>/templates/<topic>/` | Parameterised ad hoc queries (`<index>`, `<id>`, `<earliest>`) that fail loudly until the parameters are replaced |
| `incidents/<YYYY>/<case>/queries/monitoring/NN_<title>.<ext>` | Case-specific queries with real filters; stay in the incident (flat, no tool subfolders; the header names the tool; numbering shared with the incident's `queries/sql/`) |

The library is a reference, not an archive: a query enters it only when it is likely to be reused, after a result has been seen, generalised (no real IDs, hosts or dates).

## Adding a monitoring tool
1. Create `queries/monitoring/<tool>/` (`splunk`, `elastic`, `loki`, `kusto`, `cloudwatch`, `datadog` ...) with `base/` and `templates/`.
2. Pick the file extension and the comment syntax for the header (table below; the extensions are suggestions, choose one per tool and keep it). The folder names the tool, so the same extension in two tool folders (Kibana KQL and Kusto KQL are both `.kql`) is fine; in an incident folder, where tools mix, the header names the tool.
3. Write a short `queries/monitoring/<tool>/README.md`: where the data is (indexes, data views, tables, log groups), field conventions, time zone, any pitfalls.
4. Register the product in [monitoring](../monitoring.md#tools), link its library and [sync the labels](../../../scripts/tools/README.md#configuration). Record the rationale for shared decisions in [decisions](../decisions.md).
5. Optional: a read-only script that runs a saved query through the tool's API (see "Running queries" below).

| Tool | Language | Suggested extension | Header comment |
| --- | --- | --- | --- |
| Splunk | SPL | `.spl` | ```` ``` ... ``` ```` (triple backticks) |
| Elasticsearch / Kibana | ES\|QL, KQL, Lucene | `.esql`, `.kql` | `//` (ES\|QL); separate `.md` note if the language has no comments |
| Grafana Loki | LogQL | `.logql` | `#` |
| Azure Monitor / Application Insights / Data Explorer | KQL (Kusto) | `.kql` | `//` |
| AWS CloudWatch Logs Insights | Logs Insights QL | `.cwl` | `#` |
| Datadog | Log search syntax | `.ddq` | separate `.md` note |

## Header (every query file)
Library query (`BASE` or `TEMPLATE`):
```
<comment start> <KIND> | <topic> | <one-line purpose>
    Parameters: <name> = <meaning>
    Suggested time range: <e.g. last 24 hours>
    Source: <incident <slug> NN | SRC-NNN | own>
    Status: untested <comment end>
```
Incident query (`CASE`):
```
<comment start> CASE | <slug> | NN | <tool> | <one-line purpose>
    Time range: <e.g. last 24 hours, UTC>.  Save result as: logs/NN_<title>.csv
    Source: <library path it was adapted from | SRC-NNN | own>
    Status: untested <comment end>
```
**Status** is `untested` until someone has seen a result; then `verified (YYYY-MM-DD)`, only with a result file (same format as SQL). `NN` exists only in incident queries.

Splunk example (header at the top):
````
``` CASE | <slug> | 01 | splunk | Errors per hour of one application
    Time range: last 7 days, UTC.  Save result as: logs/01_errors_per_hour.csv
    Source: own
    Status: untested ```
index=<index> sourcetype=<sourcetype> log_level=ERROR
| timechart span=1h count
````

**Splunk pitfall:** a comment before a leading pipe (`| tstats`, `| rest`, `| inputlookup`) breaks the search. For such searches put the header at the **end**.

## Writing good monitoring queries
- Start from a template; reuse constructs that already ran in this project.
- Always name the time range in the header and check that the result covers it.
- Filter on indexed fields first, then parse; aggregate before you return rows.
- Production only, unless the case needs another environment; name the environment in the header.
- When quoting a path or message, check that every variant appears in the result; a quoted string is not always a substring match.
- Watch for capped or truncated values (a numeric field stuck at a type maximum means "at least", not "exactly").
- Results go to the incident `logs/`, never into the library or the wiki. Only redacted findings move on.

## Running queries
By default the agent cannot run queries: it writes the file, the person runs it and saves the result. A team may add a **read-only** script that runs one saved query file through the tool's API and writes the result to the incident `logs/`. Requirements:
- the credential is stored by the person (operating system credential store or an environment variable), never typed in chat or written to a file;
- only saved query files from `queries/` or an incident's `queries/` are accepted; unreplaced `<parameters>` and writing commands are refused;
- the agent runs it only when the person asks and the credential exists.

## Related
- [queries](../../../queries/README.md), [queries/monitoring/README.md](../../../queries/monitoring/README.md), [SQL and database scripts](sql-scripts.md), [Incidents](incidents.md), [Data handling](data-handling.md)
