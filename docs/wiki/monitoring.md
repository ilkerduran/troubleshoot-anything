# Monitoring

Last updated: YYYY-MM-DD

What already watches the system: dashboards, alerts and where each kind of log can be found, including the logs that are **not** in the monitoring tool. The triage steps in the [playbook](troubleshooting-playbook.md) start here. Queries themselves live in `queries/monitoring/` ([monitoring queries](method/monitoring-queries.md)).

## Tools
Record the product once here when there is no dashboard yet. Use the same label for dashboard references. See [source time zones](../reference/environments.md#time-zones).

| Tool | Purpose | Query library |
| --- | --- | --- |
| <tool> | <logs, metrics or traces> | <relative folder> |

## Dashboards
| Dashboard | Tool | Shows | Does not show | Owner | Link / file |
| --- | --- | --- | --- | --- | --- |
| <health overview> | <tool> | <error rate, latency per endpoint> | <batch jobs> | <team> | <link or `queries/monitoring/<tool>/base/...`> |

## Alerts
| Alert | Condition | Goes to | Runbook / first action | Status |
| --- | --- | --- | --- | --- |
| <error rate high> | <more than N errors in 5 min> | <channel, on-call> | <playbook section or known-issues key> | <active / muted / Unverified> |

## Where the logs are
| Component | Log type | In the monitoring tool? | Where (index, table, host path) | Retention | Time zone |
| --- | --- | --- | --- | --- | --- |
| <app-a> | <application log> | yes | <index=..., sourcetype=...> | <30 days> | <UTC> |
| <job-x> | <job log> | **no** | <host log folder; ask the owning team for the files> | <unknown> | <server local> |

A log that is not in the monitoring tool is a known gap: when an incident needs it, ask at once who can provide the files (put them in the incident `logs/`), and record the gap here.

## Gaps and wishes
| Gap | Impact on troubleshooting | Proposed fix | Status |
| --- | --- | --- | --- |

## Related
- [Troubleshooting playbook](troubleshooting-playbook.md), [Known issues](known-issues.md), [Applications](../reference/applications.md), [Environments (time zones)](../reference/environments.md#time-zones)
