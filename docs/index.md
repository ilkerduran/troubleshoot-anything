# Wiki index

Use the matching section only. [Kit guide](../README.md) · [Task routing](../AGENTS.md) · [Resume work](wiki/handoff.md) · [Open items](wiki/pending-work.md#open) · [Wiki entry point](wiki/index.md).

## Prompts
- [Prompts](../PROMPTS.md): ready commands for the agent, grouped by phase (setup, daily, incident, knowledge, maintenance).

## Method (generic, how the work is done)
- [Start the project](wiki/method/setup.md) covers first use, resumption, importing existing documentation and adding components.
- [Search before reading](wiki/method/retrieval.md) covers scoped lookup, evidence and fallback searches.
- [Scaling incident work](wiki/method/scaling.md) covers field ownership, metadata, live indexes and splitting large pages.
- [Working method](wiki/method/working-method.md): project first, then targeted queries, then the solution; hypotheses; triage patterns.
- [Incidents](wiki/method/incidents.md) covers [Quick, Standard and Major](wiki/method/incidents.md#documentation-levels), optional files, query numbering and closure.
- [Error memory](wiki/method/error-memory.md): errors.md, pattern keys, how errors, known issues, lessons and solutions relate.
- [Source reliability](wiki/method/source-reliability.md): trust order and status words.
- [Sources and inbox](wiki/method/sources-and-inbox.md): drop folder, source register, reading rules.
- [Monitoring queries](wiki/method/monitoring-queries.md): Splunk and other monitoring / log tools, the `queries/` structure, headers, library, running queries.
- [SQL and database scripts](wiki/method/sql-scripts.md): read rule per engine, library and incident headers, templates, results, change scripts.
- [Data handling](wiki/method/data-handling.md): what never goes into the repository, what stays local.
- [Communication](wiki/method/communication.md): executive summary, ready-to-paste questions, message drafts.
- [Continuity](wiki/method/continuity.md): handoff, pending work, decisions, log, lint.
- [Lessons learned (method)](wiki/method/lessons-learned.md): generic do / do-not rules.

## Project
- [Development](wiki/development.md) covers setup, preservation and validation commands.
- [Overview](wiki/overview.md): the system, scope, out of scope.
- [Architecture](wiki/architecture.md): components, critical path, dependencies.
- [Troubleshooting playbook](wiki/troubleshooting-playbook.md): severity and escalation, known mitigations, first steps for this system.
- [Monitoring](wiki/monitoring.md): dashboards, alerts, where each log is (and which logs are not in the monitoring tool).
- [Known issues](wiki/known-issues.md): failure modes with pattern keys and first action.
- [Lessons learned](wiki/lessons-learned.md): project-specific do / do-not rules.

## Reference catalog
- [Reference overview](reference/README.md)
- [Glossary](reference/glossary.md), [Applications](reference/applications.md), [Environments](reference/environments.md), [Servers, queues, pools](reference/servers.md), [Databases](reference/databases.md), [Who to ask](reference/who-to-ask.md)

## Errors and solutions
- [Errors](errors.md): error memory.
- [Solutions](solutions/README.md): long investigations and verified fixes.
- [Incidents](../incidents/README.md): active cases and year views.

## Queries and scripts
- [Queries overview](../queries/README.md) (same structure at the top level and in every incident), [Monitoring query library](../queries/monitoring/README.md), [SQL library](../queries/sql/README.md), [Project scripts](../scripts/README.md), [Kit tools](../scripts/tools/README.md), [Automation settings](../scripts/tools/kit.json)

## History and state
- [Decisions](wiki/decisions.md), [Handoff](wiki/handoff.md), [Pending work](wiki/pending-work.md), [Sources and connectors](wiki/sources.md), [Log](wiki/log.md)
- [Kit changelog](../CHANGELOG.md): kit version this repository started from and later kit changes.
