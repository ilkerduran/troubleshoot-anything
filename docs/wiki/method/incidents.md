# Incidents: problem folders

Every real problem is worked in its own folder. Everything about it lives there: notes, summary, questions, its queries and the results people collect. The operational rules and templates are in [incidents/README.md](../../../incidents/README.md); this page explains why and how.

## When to open a folder
Open one as soon as a real problem needs more than a one-line answer, **in the first turn**, and write every query there as a file. A problem that turns out to be trivial can still be closed in its folder; a lost chat cannot be recovered.

Name: `incidents/YYYY/YYYY-MM-DD-<short-slug>/`: a folder per year (the year of the opening date), inside it the date the problem was opened and a kebab-case slug, no customer or person names. Create the year folder with the first incident of that year. The year level keeps the list short after a few hundred incidents; the date stays in the folder name so a folder is still unambiguous when moved or quoted alone. An incident that runs into the next year stays in the year it was opened.

For new cases fill in the [standard header](scaling.md#new-case-header). Use the same template for solo and team work. Select the [index view](scaling.md#choose-a-view) used in this copy.

## Documentation levels

Start with the [README template](../../../incidents/_template/README.md) alone. The agent chooses the smallest level that fits, independently of severity. Follow [impact first](working-method.md#impact-first) for live impact at every level. Never delay mitigation for paperwork.

| Level | When to use it | Required case documentation |
| --- | --- | --- |
| Quick | A known problem or a straightforward check | Brief README, including the verified fix at resolution |
| Standard | Diagnosis requires investigation or comparison across components | README with relevant findings and a separate Solution.md when a fix is recorded |
| Major | A critical disruption or a coordinated response needs a formal account | Standard plus Problem.md, a timeline and a hypothesis table |

Start directly at the appropriate level. If a known fix fails or the scope expands, promote in place. Update `level`, preserve the ID and evidence, and add only the missing sections. Link to evidence already recorded. Do not copy the whole template, delete existing records or lower the level just to close a case.

## Document set

Use the [file triggers](../../../incidents/README.md#layout). Summaries are for readers who need them. Create questions only for actual recipients. Link from the README after creating a file. Keep the [owning record](scaling.md#what-owns-each-fact) current and avoid repeating details across pages.

For Standard or Major, add redacted findings and the current diagnosis as they become available. Add a `## Hypotheses and checks` table using the [working method](working-method.md#hypotheses) when comparing explanations. Major requires the table from the start. If no hypothesis exists yet, record why and what will be checked first.

## Statuses
`open` -> `investigating` -> `mitigated` -> `resolved`, or `blocked` (waiting on someone), or `closed`. The README owns status. Keep the status in Problem.md consistent if that file exists.

| Status | Meaning |
| --- | --- |
| `open` | Reported, not yet worked |
| `investigating` | Being worked |
| `mitigated` | Impact stopped (rollback, failover, restart, workaround), cause not yet fixed |
| `blocked` | Waiting on someone; `pending-work.md` says on whom and for what |
| `resolved` | Fix applied **and verified** with evidence |
| `closed` | Closed without full verification: the owner closed it, the problem stopped by itself, it could not be reproduced, or it was a duplicate. The reason and what was **not** verified are written in `README.md` (and in `Solution.md` if one exists, marked "partially verified"). See [recurrence](#reopen-or-new-case) when the symptom returns. |

### Reopen or new case

When a symptom of a `closed` or `resolved` case returns:

| Situation | Action |
| --- | --- |
| Within 30 days of closure (or the team's window in [decisions](../decisions.md)) and the same cause is suspected | Reopen the same case: status `investigating`, keep ID and level, add a timeline row "reopened" with the reason. |
| Later, or a different cause is suspected | Open a new case. Link the earlier case under `- Related:`. |
| Either way, when an `ERR-` entry exists for the cause | Update that entry once: last seen, count +1, link to the case. A different cause gets a new entry linked to the old one ([error memory](error-memory.md#rules)). |

A `resolved` case whose fix did not hold is reopened, never edited back to look unresolved: its `## Verification` stays and the new evidence is added below it.

## Changes during an incident

Add this section to the README on the first change. For Major, start it with the first report or alert even before any intervention. Fill the event row with the known facts.

```markdown
## Timeline (UTC)
| Time | Event or change | By (role) | Approved by (role) | Result / source |
| --- | --- | --- | --- | --- |
| YYYY-MM-DD HH:MM | <event> | <role> | <role or N/A> | <evidence> |
```

Times in the timeline are UTC (`YYYY-MM-DD HH:MM`). When a source or a person gives local time, convert it and keep the original with its zone in the "Result / source" column (`source: 14:05 CET`); check the source's zone in [environments](../../reference/environments.md) before converting.

Every action that changes something (restart, failover, rollback, configuration change, data fix, deployment) goes into the `README.md` timeline at once: UTC time, what was changed, where, by whom (role), who approved, and the result. The agent proposes actions; a person approves and carries them out, unless the person explicitly asks the agent to run a specific, approved action. A change made outside the timeline is the first thing that confuses the next investigation.

## Queries and results
- Create only the branch you use. Queries go into the incident's `queries/monitoring/` and `queries/sql/` folders (the same shape as the library in the top-level `queries/`), with one numbering across both: `queries/monitoring/01_errors_per_hour.spl`, `queries/sql/02_orders_by_status.sql`, `queries/monitoring/03_...`. The number is the handle used in conversation ("case `<slug>` 02, last 7 days").
- Each query file has a header: purpose, time range, where to save the result, source (template path or "own"), status (`untested` / `verified (YYYY-MM-DD)`).
- The person saves the result as `logs/NN_<same stem>.<ext>`. `logs/` is git-ignored and may hold unredacted data; the agent reads it, never edits or deletes it, and writes only redacted findings to `README.md`.
- Before reading a result, check that its time range matches the header; a missing day is "no data", not zero.

## Closing: the learnings pass

1. **Resolved** requires verified evidence. For Quick, append `## Verification` to the README with the action, dated check, actual result and evidence reference. For Standard and Major, put that section in [Solution.md](../../../incidents/_template/Solution.md) with the cause, fix and durations. Link to the solution from the README.
2. **Closed without full verification** requires `## Closure` in the README with the reason and what remains unverified. If a fix was attempted, record it as partially verified in the Quick closure or in a separate Solution.md for Standard and Major. A duplicate or a case with no fix needs no solution.
3. **Update affected records.** Set README status and any existing summary. Update the linked error record once with the outcome and evidence. In manual mode move the active row to the [opening year index](../../../incidents/README.md#year-indexes). Finish existing pending items and retain real follow-ups.
4. **Share durable findings.** Ask what a future investigation can reuse. For Major, review every category below. For other cases review only relevant ones. Update only pages with new information. If anything was added, link to it under `## Project learnings` in the document holding the outcome. Otherwise omit that section. Log shared changes once per [continuity](continuity.md#session-routine).

| Category | Destination |
| --- | --- |
| Reusable queries | `queries/monitoring/<tool>/templates/`, `queries/sql/<database>/` (generalised) |
| Applications and how they relate | `docs/reference/applications.md`, `docs/wiki/architecture.md` |
| How the system works | the owning topic page |
| Mistakes and how not to repeat them | `docs/wiki/lessons-learned.md`, `docs/errors.md` |
| Error codes and failure patterns | `docs/wiki/known-issues.md` (pattern key) |
| Servers, queues, pools, environments | `docs/reference/servers.md`, `environments.md` |
| Who owns what | `docs/reference/who-to-ask.md` (teams and roles) |
| Terms | `docs/reference/glossary.md` |

## Related
- [Working method](working-method.md), [Error memory](error-memory.md), [Communication](communication.md), [Data handling](data-handling.md)
