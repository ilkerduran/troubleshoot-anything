# Source reliability

Not everything written down is true, and not everything said is meant the way it sounds. The wiki stays useful only if every claim carries how sure we are.

## Trust order
1. The project's own data: exports from the configuration database or inventory, configuration files, logs, query results.
2. The team's documentation (knowledge base, wiki pages owned by the system's team).
3. This repository's own wiki.
4. Statements by people, in conversation or in chats.

All of them can be stale. When a document looks old, or two sources disagree, **keep both and ask**; do not pick one silently.

## Status words
| Word | Meaning |
| --- | --- |
| `Confirmed` | Supported by data or a document; name the source (query NN, SRC-NNN, file) |
| `Unverified` | Only stated by a person or in a chat |
| `Inferred` | Reasoned from names or structure, not checked |
| `Unknown` | Not known; to be filled in when a case or a document shows it |

## Rules
- Record a statement as "stated by `<role>` on `<date>`" and `Unverified`. Then check it against data, or ask one short question.
- If data contradicts a statement, keep both and ask.
- Never fill a gap with an assumption. "Unknown" is a valid, useful answer; a guess written as a fact misleads every later search.
- A hypothesis is not closed by a statement or by a matching configuration; only by compared data.
- Re-check an old fix before reusing it: version, environment and scope may have changed.

## Review dates

For volatile facts, keep the source ID or evidence link and add `Last verified` and `Review after` to the owning table. Use ISO dates (UTC) or `Unknown`. Choose the review interval based on how often the fact changes. When the date arrives, check the source again before relying on it. Record the result and advance the dates only after verification. Preserve conflicts and flag missing evidence. The [checker](../../../scripts/tools/README.md) reports reminders without changing status.

## Related
- [Working method](working-method.md), [Sources and inbox](sources-and-inbox.md)
