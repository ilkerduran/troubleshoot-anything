# Communication: summaries, questions and messages

The agent drafts; people decide and send. The agent never sends e-mails or chat messages and never posts to tickets on its own.

## Problem.md: the executive summary
Create for Major cases or when a separate summary is needed.
- One screen; a manager understands it in one minute.
- Sections: what is happening, impact (numbers with dates), where we are (known / not known yet), what we need (from whom), next steps.
- No log excerpts, no IDs unless essential. Update the status line whenever it changes, and at least at the update cadence of the case severity in the [playbook](../troubleshooting-playbook.md#severity-and-escalation).

## Open_Questions.md: questions ready to paste
Create with the first question for another team or role.
- One question per message, answerable in one sentence, concrete (component, UTC time, one example), no jargon.
- Each with: to whom (team or role, channel if known), why (one line), status (`not sent`, `sent <date>`, `answered <date>`).
- When answered: record the short answer, where it was used, and update `README.md`. An answer is a statement: `Unverified` until data confirms it.

## E-mails and longer messages
Drafts go to the incident `outbox/` (git-ignored; drafts that span several incidents go to the top-level `outbox/`): `Draft_<topic>_<yyyyMMdd>.md`; the text actually sent is saved as `Sent_<topic>_<yyyyMMdd>.md` when the person shares it.

Structure that works:
```
Hi <name>,

<One line: what I understood / the direction.>

Just to clarify:
* <term>: <one line>

Facts:
* <fact> - <cause or owner>

Questions:
1. <topic>: <one direct question>

What I can propose next:
1. <action>. <benefit>

Kind regards
```
Rules:
- 150 to 250 words. Cut justification, not facts.
- Rounded numbers and percentages, not raw counts, timestamps or IDs.
- No tables in messages; short labelled blocks and lists.
- No hedging paragraphs: caveats stay in the incident notes and go to the person in the chat, who decides what to mention.
- **Never state an unverified cause as a fact.** If the person wants it in the message, say in the chat that it is unverified and let them decide.

Write your team's own style rules (greeting, sign-off, chat etiquette) into your copy of this page as general rules; never personal or mail-specific content.

## Pending work
Anything drafted but not sent, or waiting for an answer, gets one row per incident in `docs/wiki/pending-work.md`.

## Related
- [Incidents](incidents.md), [Continuity](continuity.md), [incident templates](../../../incidents/_template/)
