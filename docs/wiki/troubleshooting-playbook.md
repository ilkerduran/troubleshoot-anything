# Troubleshooting playbook

Last updated: YYYY-MM-DD

> First steps for this system. Start with section 0 (generic); grow sections 1 and later from documentation and solved incidents.

## 0. Before you ask for any query
Use what the project already knows ([working method](method/working-method.md)): known issues and Errors by symptom and pattern key, earlier incidents, reference pages, query templates, a documentation search for the component and error text. Ask a person only for what is missing. Then ask for the few queries that show when it started, how large it is and why it happens.

## Severity and escalation
> Fill in from your team's incident process; this differs per team, so the kit only gives the frame. When users are affected now, follow "Impact first" in the [working method](method/working-method.md).

| Severity | When (examples) | Response | Escalate to (team or role) | Notify |
| --- | --- | --- | --- | --- |
| <1 / critical> | <core function down for all users; data loss> | <immediately, around the clock> | <on-call, owning team, incident manager> | <stakeholders, status page> |
| <2 / high> | <core function degraded; one region or segment down> | <within N minutes in working hours> | <owning team> | <service desk> |
| <3 / medium> | <non-core function failing; workaround exists> | <same day> | <owning team queue> | |
| <4 / low> | <cosmetic, single user> | <planned> | | |

Status updates while impact lasts (fill in): severity 1 every <30> minutes, severity 2 every <60> minutes, through <channel or role>. The agent drafts each update from the case README into `outbox/` (Major: refresh `Problem.md`); a person sends it. Format: [communication](method/communication.md#problemmd-the-executive-summary).

## Known mitigations
| Situation | Mitigation | Risk | Who may approve |
| --- | --- | --- | --- |
| <bad deployment> | <rollback / switch the load balancer to the previous side> | <...> | <role> |

## 1. Triage (first minutes)
1. <Dashboard or query that shows overall health> (see [monitoring](monitoring.md)).
2. <Query that lists errors returned to clients in the last hour.>
3. Classify:
   - <Global failure> -> check the critical path ([architecture](architecture.md)).
   - <One segment slow> -> split the time across hops; compare with last week.
   - <Only one kind of client affected> -> check the component that only they use.

## 2. Find the identifiers
<Which ID to take from the first evidence, and how to follow it through the components.>

## 3. Record the work
Open an incident folder, search `errors.md` and `known-issues.md` by pattern key, and record the outcome ([incidents](method/incidents.md)).

## Related
- [Known issues](known-issues.md), [Architecture](architecture.md)
