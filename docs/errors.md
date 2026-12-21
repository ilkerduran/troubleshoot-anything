# Errors

Canonical error memory for this repository. Search here (by pattern key, component, command or error text) before diagnosing anything. Why and how: [error memory](wiki/method/error-memory.md).

- One entry per distinct cause. Recurrences update the existing entry.
- Status: open | investigating | resolved | closed (without full verification, reason given) | blocked | superseded.
- Resolved requires verification evidence.
- Long investigations live in `solutions/`; incident detail in `../incidents/<YYYY>/<case>/`.
- Secrets and personal data are redacted; excerpts are short.

## Index

Search by key, symptom or ID. Keep one row per cause; add a new cause at the bottom and update a recurrence in place. Link the ID to its entry below or to a detailed record in [solutions](solutions/README.md). Archive older detail under `solutions/archive/` while retaining the summary, status, count and link here. Update both row and record on recurrence.

| ID | Title | Status | Area | Pattern key | Last seen | Count |
| --- | --- | --- | --- | --- | --- | --- |

Mistakes made while maintaining the kit itself are recorded here too, with Area `kit`.

## Entry format

Use the [recording guide](wiki/method/error-memory.md#how-much-to-record). For a brief entry use the index fields plus one short note on symptom, attempts, outcome, verification and prevention. Link to evidence instead of repeating an investigation. The full format follows.

```markdown
### ERR-YYYYMMDD-NNN: <descriptive title>
- First seen: YYYY-MM-DD | Last seen: YYYY-MM-DD | Occurrences: 1
- Status: open
- Area: <component/subsystem>
- Pattern key: <component>/<failure>
- Symptom: Expected <...>; observed <...>. `<short error text>`
- Context: <operation, environment, version, affected paths>
- Cause: <confirmed explanation> | Unconfirmed hypothesis: <...>
- Attempts:
  1. YYYY-MM-DD: <what was tried> -> <outcome>
- Resolution: <applied fix> | Unverified proposal: <...>
- Verification: <check performed> -> <actual result>, YYYY-MM-DD, <evidence>
- Prevention: <rule, test, alert or check added; link>
- Related: <ERR-..., DEC-..., incident, solution>
- Applicability: <versions/environments where this holds; when to revalidate>
```

## Entries
