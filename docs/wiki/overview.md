# Overview

Last updated: YYYY-MM-DD

> Use [Start the project](../../PROMPTS.md#start-the-project). Keep this page to one screen.

## System
<System name or alias>

<Optional one-sentence description>

## Scope of this repository
- In scope: <applications, environments, kinds of problems>
- Out of scope: <what other teams own; environments not recorded>

## Critical times
When a failure hurts most, and when the system is busy anyway (so a peak is not mistaken for a problem).

| Time (UTC) | What happens | Why it matters |
| --- | --- | --- |
| <daily 08:00-18:00 local> | <peak business hours> | <highest user impact> |
| <daily 02:00> | <batch / report run> | <late batch delays the next day> |
| <month-end, year-end> | <closing, invoicing> | <deadlines, higher volume> |

## Tools
See [monitoring](monitoring.md), [databases](../reference/databases.md) and [sources and permissions](sources.md) for the current catalogs.

## Current state
<What works, what is being built; link to [handoff](handoff.md).>

## Related
- [Architecture](architecture.md), [Troubleshooting playbook](troubleshooting-playbook.md)
