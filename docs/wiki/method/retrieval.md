# Search before reading

Use the smallest amount of context that answers the question. Safety and evidence requirements always apply. No token ceiling justifies skipping a required check.

## Choose a starting point

1. Use the rules already loaded from [AGENTS.md](../../../AGENTS.md). For a discussion, stop there unless the answer depends on project facts.
2. Locate the task in the routing table. Use the matching section of the [index](../../index.md) for unfamiliar paths. Look up unfamiliar terms in the [catalog](../../reference/README.md). Read the [overview](../overview.md) for onboarding or changed scope.
3. Search matching rows by stable ID, pattern key, component, alias, symptom or time window. For a named case read its current state first. For a portfolio summary use the selected [incident view](scaling.md#choose-a-view) and open pending items. Include all relevant incidents when asked for a complete report.
4. Open only relevant sections. Follow evidence to the owning source before acting. Reuse unchanged context within a session. Recheck mutable state, versions, environment and scope before reusing a fix.

With the [kit tools](../../../scripts/tools/README.md), use `python3 scripts/tools/kit.py search "consumer lag" --limit 5` to find candidate files, then `python3 scripts/tools/kit.py context <incident-id>` to resume a case. Check truncated groups against the case records. Use `python3 scripts/tools/kit.py status` for totals across cases.

## Example from the repository root

Replace the illustrative keys. `kit.py search` works the same on every OS. Otherwise use ripgrep (`rg`, all OS) or the shell below, or the file search of your editor or agent. Search local indexes first. Show paths or matching lines before expanding large results.

**macOS, Linux (sh) or ripgrep on any OS**

```sh
rg -ni -m 5 'queue/consumer-backlog|consumer lag' docs/errors.md docs/wiki/known-issues.md docs/solutions/README.md incidents/README.md
rg -il 'consumer|backlog' docs/reference queries incidents -g 'README.md' -g 'Solution.md' -g 'Problem.md' -g '!**/_template/**' -g '!**/logs/**' -g '!**/outbox/**'
awk '/^## Current state and next step$/{show=1; next} /^## /{show=0} show' "$case_dir/README.md"
```

**Windows (PowerShell)**

```powershell
Select-String -Pattern 'queue/consumer-backlog|consumer lag' -Path docs/errors.md, docs/wiki/known-issues.md, docs/solutions/README.md, incidents/README.md | Select-Object -First 20
Get-ChildItem docs/reference, queries, incidents -Recurse -Include README.md, Solution.md, Problem.md | Where-Object FullName -notmatch '[\\/](_template|logs|outbox)[\\/]' | Select-String -Pattern 'consumer|backlog' -List | Select-Object Path
$s = $false; Get-Content "$case_dir/README.md" | ForEach-Object { if ($_ -match '^## ') { $s = $_ -eq '## Current state and next step' } elseif ($s) { $_ } }
```

`-m 5` limits matches per file; remove limits for completeness checks. The last line of each block prints one section after setting `case_dir` to the selected incident folder. The wider search can also return matching index files.

No match is inconclusive. Try aliases, error fragments and related components, then search year indexes, archived details and relevant source files. Check the [source policy](../sources.md) before external research. Keep conflicting evidence and ask one focused question if still blocked. Inspect raw results only for the relevant case, checking time coverage before drawing conclusions.

## Keep navigation small

| Record | Search first | Follow when relevant |
| --- | --- | --- |
| Failure | [Errors](../../errors.md) ID, key, symptom and status | Matching entry or linked investigation in [solutions](../../solutions/README.md) |
| Incident | [Active or year view](scaling.md#choose-a-view) | Matching case README or solution |
| Decision | [Decision index](../decisions.md) | Linked rationale and supersession chain |
| Query | [Monitoring](../../../queries/monitoring/README.md) or [SQL](../../../queries/sql/README.md) index | Tool or database, topic and matching query header |
| Session | [Handoff](../handoff.md) and [open items](../pending-work.md) | Named case or linked [history](../log.md) |

Keep existing small tables in place. Split only growing sections as described on their owning pages. Leave links in the parent and update both sides in the same change. Indexes point to evidence. Never copy full records into them.
