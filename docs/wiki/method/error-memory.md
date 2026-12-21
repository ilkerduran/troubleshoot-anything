# Error memory

Search [the register](../../errors.md) before diagnosis. Keep one record per cause and link to the original evidence.

## How much to record

- **Production failures** need the full record, including impact, cause or open hypothesis, attempts, verification and prevention. Reference case evidence by link or query number.
- **Failed commands, queries, configuration or tool errors, wrong assumptions and technical corrections** need a short diagnostic, outcome and prevention rule. Keep IDs, dates, recurrence count, status and evidence. Expand if impact or complexity warrants it.
- **Isolated typos and expected negative tests** need an entry only if they reveal a reusable lesson or recur unexpectedly. Routine search misses create no entry.

## Rules
- One entry per distinct **cause**. The same cause seen again updates the existing entry: last-seen date, occurrence count, new evidence.
- A new cause for a similar symptom gets a new entry, linked to the old one.
- Every entry has a **pattern key**: a stable, searchable label `<component>/<failure>` (for example `queue/consumer-backlog`, `db/lock-timeout`, `deploy/config-missing`). Use the same key in `known-issues.md`, incidents and solutions.
- ID: `ERR-YYYYMMDD-NNN`, where the date is the day the entry is created and `NNN` the sequence number of that day (`001`, `002` ...). The ID never changes, also when the failure recurs later.
- Status: `open`, `investigating`, `resolved`, `closed`, `blocked`, `superseded`. `resolved` needs verification evidence (what was checked, result, date); `closed` means it stopped or was closed without full verification, with the reason and what was not verified.
- Keep excerpts short and redacted. Long investigations go to `docs/solutions/<topic>.md` and are linked.

## How the pages relate
| Page | Holds | Written when |
| --- | --- | --- |
| `docs/wiki/known-issues.md` | Documented failure modes with first action (from documentation or repeated experience) | A failure mode is learned |
| `docs/errors.md` | What actually happened to us, with evidence and recurrence | A recordable failure occurs |
| `docs/wiki/lessons-learned.md` | One-line do / do-not rules distilled from errors | A mistake is understood |
| `docs/solutions/` | Detailed, reusable fixes | A fix is verified and reusable |
| `incidents/<YYYY>/<case>/` | The full story of one problem | A real problem is worked |

## Mistakes of the agent count too
Record incorrect diagnoses, misread results, failed queries and technical corrections with a prevention rule. Use the same threshold for people and agents.

## Related
- [errors.md](../../errors.md) (entry format), [Known issues](../known-issues.md), [Lessons learned (method)](lessons-learned.md)
