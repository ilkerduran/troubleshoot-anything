# Architecture

Last updated: YYYY-MM-DD

> Fill in from documentation and data, with a status word on every claim ([source reliability](method/source-reliability.md)).

## Components
| Component | Role | Runs on / where | Logs to | Owner team | Status |
| --- | --- | --- | --- | --- | --- |
| <app-a> | <what it does> | <host group, cluster> | <index / table> | <team> | Confirmed (SRC-NNN) |

## Critical path
<The chain one request passes through, step by step. Mark which step stops everything when it fails.>

## Data flow and identifiers
<Which ID follows a request through which components (correlation ID, order ID ...), and where it is lost.>

## Dependencies
<Databases, queues, external services, certificates, load balancers.>

## Where changes come from
"What changed around the start?" is one of the first questions of every incident. List every way the system can change and how to see its recent changes.

| Change source | Examples | How to see recent changes | Owner |
| --- | --- | --- | --- |
| Deployments | <application releases, hotfixes> | <deployment tool history, release notes> | <team> |
| Configuration | <configuration store, environment settings> | <change history of the store> | |
| Feature flags | <flag service> | <audit log of the flag service> | |
| Infrastructure | <patching, certificates, load balancer, network, scaling> | <change calendar, tickets> | |
| Data and partners | <master data loads, partner API changes> | <load logs, partner notices> | |
| Schedules | <batch jobs, month-end runs> | <scheduler history> | |

## Open questions
-

## Related
- [Overview](overview.md), [Applications](../reference/applications.md), [Known issues](known-issues.md)
