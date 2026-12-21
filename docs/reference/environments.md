# Environments and instances

Last updated: YYYY-MM-DD

## Environments recorded in this repository
| Environment | Aliases | Recorded? | Source | Notes |
| --- | --- | --- | --- | --- |
| <Production> | <PROD, P> | yes | <SRC-NNN or decision> | default for every query |
| <Pre-production> | <PREP> | only when a case needs it | | |

## Instances / regions / data centers
| Instance | Where | Status | Source | Last verified | Review after |
| --- | --- | --- | --- | --- | --- |
| <default> | <region, data center> | Confirmed / Unknown | <SRC-NNN, case, query> | Unknown | Unknown |

## Time zones
The repository writes times in UTC (see `AGENTS.md`). Record here what every source uses, so a time can be converted without guessing.

| Source | Time zone | Daylight saving? | Evidence | Notes |
| --- | --- | --- | --- | --- |
| Servers (system clock, application log files) | <UTC / local, e.g. Europe/Vienna> | <yes / no> | <how it was checked: a log line vs a known UTC event, a config file> | |
| Monitoring tool (what the search shows) | <UTC / user setting> | | | <check the user setting before reading a screenshot> |
| Database datetime columns | <UTC / local, per database or column> | | | <columns with a different zone: list them> |
| Scheduled jobs (when they start) | <time zone of the scheduler> | | | |
| People and chats | <local time of the team> | | | convert before writing to a file |

## Naming rules
<How environment, role and location are encoded in host and account names, with the source.>

Before searching or proposing a fix, name the environment and instance. Do not assume where a host runs: record it per host when data shows it.
