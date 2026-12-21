# Solution: <short title>

> For Standard and Major fixes. For a partially verified fix use `closed`, set verification to partial and link to the gaps in the case README.

- Resolved or closed: YYYY-MM-DD | Verification: full <!-- full | partial (not verified: ...) --> | Related: ERR-..., [README](README.md)

## Problem in one line
<One sentence and a link to the impact details in the README.>

## Durations
<!-- From the README timeline; write Unknown when a time is not known. -->
| Measure | Value |
| --- | --- |
| Impact window | <start> to <end> UTC |
| Detected after | <time from impact start to first report or alert> |
| Mitigated after | <time from impact start to impact stopped> |
| Resolved after | <time from impact start to verified fix> |

## Root cause
- Latent cause: <the gap that existed (missing field, bad setting, capacity limit) and since when, with evidence; Unknown if unconfirmed>
- Trigger: <what made it matter now (deployment, data change, load) and when, with evidence; Unknown if unconfirmed>

## Fix
<What was changed, where, by whom (role), when; link to docs/solutions/ if a reusable fix exists.>
- Rollback: <how to undo the fix, or "not needed" with the reason>.

## Verification
<What was checked, the result, the date.>

<!-- Add Prevention, Follow-ups or Project learnings only when applicable.
Link to the owning records. Put outstanding actions in pending work. -->
