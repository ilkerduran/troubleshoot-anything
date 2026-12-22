# Continuity: the repository is the knowledge base and memory

An agent forgets everything between sessions, and people go on holiday. The work survives only in the repository. These pages keep it continuous.

| Page | Purpose | Updated | Where new entries go |
| --- | --- | --- | --- |
| `docs/index.md` | Links to every page, grouped by type | When a page is created, renamed or removed | In the matching group |
| `docs/wiki/handoff.md` | Project-wide state, blockers and next action | When shared state changes | Replace the current text |
| `docs/wiki/pending-work.md` | One row per incident that waits for something (to send, waiting for, to do) | When something starts or stops waiting | Bottom of the open table |
| `docs/wiki/decisions.md` | Dated decisions with context, rationale, rejected alternatives | When a rule or approach is decided | **Top** (newest first) |
| `docs/wiki/log.md` | Append-only timeline of shared knowledge changes | After each substantive project-wide change | **Bottom** (newest last) |
| `docs/errors.md` | One row and entry per cause | On a recordable failure or recurrence | New cause: bottom of the index; recurrence: update its row in place |

## Decision entry
```markdown
### DEC-YYYYMMDD-NN: <title>
- Date: YYYY-MM-DD
- Status: proposed | accepted | superseded by DEC-...
- Context: <why a decision was needed>
- Decision: <what was decided>
- Rationale: <why>
- Rejected alternatives: <what else was considered>
- Consequences: <what changes>
- Evidence: <who decided (role), link>
```
Newest first; never delete, mark superseded and link the replacement.

## Log entry
```markdown
## [YYYY-MM-DD] <op> | <subject>
- <what was done; pages created or updated; IDs involved>
```
`<op>`: `init`, `ingest`, `incident`, `result`, `solution`, `change`, `lint`, `decision`. Newest at the bottom; correct a past entry with a new one.

## Parallel work

Working alone requires no extra setup. Use the same incident template and checks in both cases.

- For concurrent tasks, use a separate checkout and branch per active writer. Follow the team's Git workflow and obtain authorization for publishing. Each agent reads the current case state before editing. Prefer [on-demand indexes](scaling.md#choose-a-view) to avoid shared table edits.
- Different incidents can progress independently. For the same incident, agree which role updates its README, timeline and query numbers. Other contributors can analyze evidence and provide redacted findings. On transfer, record the next action and role in the incident README.
- Keep case details in the case. Refresh the shared handoff only for project-wide changes and preserve unrelated work. Edit only affected rows in shared indexes and pending items.
- Before integration, compare against the latest shared state. Check for duplicate case paths, IDs and query numbers. Reconcile matching causes and count each occurrence once. For distinct records with a colliding ID, keep the published ID, renumber the incoming record and update its links. Preserve both timelines and rerun the [checks](../development.md#checks). If evidence conflicts, ask the owning role.

## Session routine
**Start** with the task route in [AGENTS.md](../../../AGENTS.md). [Search before reading](retrieval.md). Check inbox filenames during project work. Process inputs only within the task and source permissions. General discussion and read-only reviews require no bookkeeping.

**During work** update the owning page with dated evidence. Keep observations in the case. Add new terms or dependencies to the reference catalog only if useful beyond this case, marked Unverified until confirmed. Keep the incident README authoritative. Refresh the chosen view on opening, changing, closing or reopening a case. In manual mode update the corresponding rows. Checkpoint long tasks in the case README or the project handoff as appropriate.

**Finish** by updating only what changed. Run applicable [checks](../development.md#checks) and report outcomes and gaps. Never rewrite a page just to refresh its date.

| Change | Update |
| --- | --- |
| New finding, action or next step | Case README and any affected existing summary or view |
| Waiting item starts, changes or ends | Pending row for that case |
| Project-wide state, blocker or next action changes | Shared handoff |
| Durable discovery or decision helps future investigations | Owning page, affected links and one shared log entry |
| Discussion, read-only review or unchanged state | No bookkeeping |

Keep immediate action records and [error capture](error-memory.md) independent of the shared wiki update decision.

## Lint (periodic health check, on request)
Search across all years and archives for this task. Report and fix what is mechanical: broken links, pages missing from the index, orphan pages, contradictions between pages, stale claims, open questions that piled up, queries still `untested` with a result file in `logs/`, incidents whose status does not match `pending-work.md`, personal data or secrets in files.

## Related
- [Prompts](../../../PROMPTS.md), [Communication](communication.md)
