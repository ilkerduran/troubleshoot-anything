# Pending work

Last updated: YYYY-MM-DD

Items waiting to be sent, waiting for someone's answer, or waiting to be done. The incident README stays the source of truth; search Open by case or role when resuming work.

Rules:
- One row per incident. Type: **to send**, **waiting for**, **to do** (a row may combine types).
- No personal names; use teams or roles.
- When nothing waits any more, move the row to "Done" with the date; do not delete it.

## Open
The optional Due column takes a UTC date (`YYYY-MM-DD`) or `Unknown`. The [status command](../../scripts/tools/README.md) counts dates before today as overdue.

| # | Type | Item | Incident | Next action | Added | Due |
| --- | --- | --- | --- | --- | --- | --- |

## Done

Group completed rows by completion year. When this section grows, move older groups intact to `pending-work/YYYY.md`, fix relative links and leave one year link here. Reopen with a new Open row and keep the original completion history.

| # | Item | Incident | Done |
| --- | --- | --- | --- |
