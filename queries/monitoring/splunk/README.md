# Splunk

Worked example of a log tool folder. Replace the placeholders with your environment's facts when adopting the kit.

## Where the data is
| Index | Sourcetype(s) | Holds | Environment |
| --- | --- | --- | --- |
| `<index>` | `<sourcetype>` | <application logs of app-a> | production |

## Conventions and pitfalls
- Header comment in triple backticks at the top; at the **end** when the search starts with a pipe (`| tstats`, `| rest`, `| inputlookup`), because a comment before a leading pipe breaks the search.
- Filter on `index`, `sourcetype` and `host` first, then parse; `stats` before returning rows.
- Time zone of `_time` in results: <UTC / local>. Splunk shows `_time` and `strftime` output in the time zone of the user's Splunk profile, not the server's. Set the profile to UTC for investigations or name the zone in every result and finding.
- Searching for one ID: use `TERM("<id>")` when the ID is a whole token (no spaces or major breakers); it uses the index instead of scanning raw text.
- Comparing windows (now vs a week ago): put both windows in the search line, `(earliest=... latest=...) OR (earliest=... latest=...)`, instead of one long range that reads the days in between.
- <Field conventions: which field carries the correlation ID, the log level, the duration.>
- <Known capped or truncated fields.>
