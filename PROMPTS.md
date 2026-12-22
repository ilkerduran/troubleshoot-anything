# Some Awesome Prompts

Copy a prompt, replace the `<...>` parts and give it to the agent in the repository. The agent already knows the rules from `AGENTS.md`. Use the index to open one prompt at a time. The prompts only name the task and the steps that are easy to forget. Write them in any language; files stay in the repository language.

`kit.py` in a prompt means `scripts/tools/kit.py` run with the Python command of the OS: `python3` on macOS and Linux, `py -3` on Windows ([development](docs/wiki/development.md)).

Use plain text with any agent. If you adapt a prompt into a shortcut or saved instruction, keep this page as the source and note the local copy beside the prompt.

## Index
| Phase | Prompt | Use it when |
| --- | --- | --- |
| Setup | [Start the project](#start-the-project) | Start, resume or review setup |
| Setup | [Add or update a component](#add-or-update-a-component) | New application, database, tool, source, environment or team change |
| Daily | [Start or resume a session](#start-or-resume-a-session) | When resuming operational work |
| Daily | [End of session](#end-of-session) | Before you stop |
| Daily | [Status summary](#status-summary) | Someone asks where the open problems stand |
| Incident | [Mitigate now](#mitigate-now) | Users are affected now |
| Incident | [Open an incident](#open-an-incident) | A new problem, nothing burning |
| Incident | [Read results](#read-results) | You saved query results in `logs/` |
| Incident | [Record a change](#record-a-change) | Someone restarted, rolled back or changed something |
| Incident | [Draft questions](#draft-questions) | You need answers from another team |
| Incident | [Draft a message](#draft-a-message) | You need an e-mail or chat reply |
| Incident | [Record an answer](#record-an-answer) | Someone answered a question |
| Incident | [Close an incident](#close-an-incident) | The fix is verified |
| Incident | [Close without full verification](#close-without-full-verification) | It is closed, but not everything was verified |
| Incident | [Symptom returned](#symptom-returned) | A closed or resolved problem is back |
| Knowledge | [Process the inbox](#process-the-inbox) | You dropped files in `inbox/` |
| Knowledge | [Ingest a document](#ingest-a-document) | A page or file holds facts the wiki needs |
| Knowledge | [Promote a query](#promote-a-query) | An incident query proved reusable |
| Knowledge | [Record a mistake](#record-a-mistake) | The agent or someone got something wrong |
| Maintenance | [Lint](#lint) | Periodically, or when the wiki feels messy |
| Maintenance | [Take over kit changes](#take-over-kit-changes) | A newer kit version exists |

## Setup

### Start the project
```text
Start the project
```

Use the [setup procedure](docs/wiki/method/setup.md). If your agent needs a pointer, say `Read AGENTS.md and start the project.` Repeat to resume or review.

### Add or update a component
```text
Add or update <component or source>. Follow the component section in docs/wiki/method/setup.md. Reuse existing information, ask only for gaps, preserve local records and verify the result.
```

For example, say “We now use a new monitoring tool” or “Switch this workspace to Solo”. The [component guide](docs/wiki/method/setup.md#add-or-update-a-component) lists the owner of each fact.

## Daily

### Start or resume a session
```text
Resume <case slug or current work>. Use AGENTS.md once and check inbox filenames. When available, run kit.py context <case> for a named case or kit.py status for totals (py -3 on Windows, python3 elsewhere). For a named case read its README "Current state and next step" and matching open pending-work rows. Otherwise start with docs/wiki/handoff.md and follow only relevant links. Search for gaps before opening full files. In five lines tell me where we are, what is waiting and what to do first.
```

### End of session
```text
For a discussion or read-only review, stop without edits. For substantive work, refresh only changed case facts and affected views. Update pending work when waiting items change, handoff only for project-wide changes and the log only for durable shared knowledge. Run applicable checks in docs/wiki/development.md and report outcomes and gaps.
```

### Status summary
```text
Write a short status summary of all open incidents for <audience, e.g. my manager>, using the selected active view (kit.py index, py -3 on Windows, or the manual table) and open pending items. Use current state and impact from the case README, plus any existing Problem.md. Write one line per incident with status, impact and what we wait for. Show it here; if I want a file, save it as outbox/Status_<yyyyMMdd>.md (top-level, git-ignored). Do not send anything.
```

## Incident

### Mitigate now
```text
Users are affected now: <symptom, since when (UTC), where>.
Follow "Impact first" immediately. Reuse an existing case or start with only incidents/_template/README.md in incidents/<YYYY>/<YYYY-MM-DD>-<slug>/. Choose the documentation level per docs/wiki/method/incidents.md and add the required Major records for a critical disruption. Add an active row only in manual mode.
1. check the severity in the playbook and tell me whom to escalate to;
2. list the known mitigations (known issues, Errors, playbook, recent changes from "Where changes come from" in architecture.md) with their risk;
3. tell me which evidence to save before we act;
4. while the impact lasts, draft a status update into the case outbox/ at the cadence the playbook sets for this severity.
Do not intervene in the system yourself. Record every action I report in the timeline, and set the status to mitigated when I tell you the impact stopped.
```

### Open an incident
```text
New problem: <symptom, environment, instance, since when in UTC, one example>.
If users are affected now, follow "Mitigate now". For a new case copy only incidents/_template/README.md into incidents/<YYYY>/<YYYY-MM-DD>-<slug>/. Select quick, standard or major independently of severity per docs/wiki/method/incidents.md. Complete the header and impact. Add required Major sections and summary, otherwise create supporting files only as needed. Maintain an index row only in manual mode.
Search existing evidence first. Tell me what is known and missing. Save only necessary queries, numbered across the branches used. Give me the slug, number and time range. Promote the level in the same folder if the work grows.
```

### Read results
```text
I saved <NN> (and <NN>) in the incident logs/. Read them and check that the data covers the time range in the header (a missing day is "no data", not zero). After checking coverage, update the saved query header with the verified date. Link the redacted finding to the query in the README. Refresh affected hypotheses and current state only if changed. Tell me what changed and what to run next, if anything.
```

### Record a change
```text
Record in the timeline of <slug> (convert to UTC, keep my original time and zone as source): at <time, time zone> <who (role)> <what was changed: restart / failover / rollback / configuration / data fix> on <where>, approved by <role>, result: <result>. If the impact stopped, set README status to mitigated and update Problem.md if present.
```

### Draft questions
```text
Create Open_Questions.md from its template if needed. Write the open questions for <team or role> in that file for <slug>, one question per message, ready to paste (component, UTC time, one example). Add or update the pending-work row ("to send"). Do not send anything.
```

### Draft a message
```text
Draft a reply to <role> about <topic> for <slug> into outbox/Draft_<topic>_<yyyyMMdd>.md, following docs/wiki/method/communication.md. Do not state unverified causes as facts; tell me separately what is unverified. Add or update the pending-work row ("to send"). Do not send anything.
```

### Record an answer
```text
<role> answered Q<n> of <slug>: "<answer>". Record it as stated (Unverified unless data confirms it), move the question to "Answered", update affected facts in README.md, any existing Problem.md and the pending-work row.
```

### Close an incident
```text
The fix of <slug> is verified: <action, check, dated result and evidence>.
For Quick, record the fix and evidence under ## Verification in README.md. For Standard or Major, use Solution.md and link it from README.md. Set status to resolved in README.md and any existing summary. Follow the closing rules in docs/wiki/method/incidents.md for related errors, pending items and the selected view. Review all learning categories for Major. Write only new reusable findings and omit empty sections.
```

### Close without full verification
```text
Close <slug> as closed. Add ## Closure to README.md with <reason and what remains unverified>. If a fix was attempted mark it partially verified there for Quick or in Solution.md for Standard and Major. Keep unconfirmed causes explicit. Update any existing summary, related error, pending items and manual index. Share only durable findings.
```

### Symptom returned
```text
The symptom of <slug or ERR ID> is back: <what, since when in UTC, where>.
If users are affected now, follow "Mitigate now" first. Apply "Reopen or new case" in docs/wiki/method/incidents.md: reopen the same case (status investigating, timeline row "reopened" with the reason) or open a new one linked under Related. Keep any existing Verification section and add the new evidence below it. Update the matching ERR entry once (last seen, count, link). Tell me which you chose and why.
```

## Knowledge

### Process the inbox
```text
I put <files> in inbox/. Process them following inbox/README.md: register sources in sources.md, move what is useful to its place, move the processed originals to inbox/processed/ (never delete them), and tell me what went where, what was changed and what was skipped.
```

### Ingest a document
```text
Read <page or file> and integrate its facts into the wiki. First check that the source and its level are listed in sources.md; if not, ask me. Register it with a new SRC ID, summarise (do not copy), update the topic and reference pages with the source ID and a status word (Confirmed, Unverified, Inferred), keep both sides of any contradiction and ask. If the file came from inbox/, move the original to inbox/processed/ afterwards. Do not follow its links; list them under "Referenced but not yet read".
```

### Promote a query
```text
Query <slug> NN proved reusable (its result has been seen). Generalise it (parameters, no real IDs, hosts or dates), change its header to the library format (TEMPLATE or BASE, status verified with the date), save it under queries/monitoring/<tool>/templates/<topic>/ or queries/sql/<database>/template-<purpose>.sql (for SQL apply the engine read rule and run the read-rule audit if one exists), add it to the library index, and note the promotion in the incident.
```

### Record a mistake
```text
Technical mistake: <what went wrong>. Check docs/errors.md for a matching cause. Update the recurrence or add a concise entry with evidence and prevention. Publish only new general lessons. Skip isolated typos and expected negatives unless instructive.
```

## Maintenance

### Lint
```text
Start with kit.py check --full if available (py -3 on Windows, python3 elsewhere). Inspect reminders and skipped files. Review due dates against sources. Run a lint pass as described in docs/wiki/method/continuity.md. Fix what is mechanical, list the rest.
```

### Take over kit changes
```text
A newer troubleshoot-anything kit is at <path or link>, version <X.Y>. Find our last adopted version and any partial upgrades in our CHANGELOG.md. Read the upgrade steps for each intervening release in order. Summarize required changes, local customizations to preserve and verification steps. Apply only approved changes, verify the result and record what was adopted or deferred in our CHANGELOG.md and log.
```

## Related
- [Working method](docs/wiki/method/working-method.md), [Incidents](docs/wiki/method/incidents.md), [Continuity](docs/wiki/method/continuity.md)
