# Data handling and security

A troubleshooting repository collects evidence from production. The evidence must stay local; only redacted knowledge is shared.

## Never in a versioned file
- Secrets: passwords, API keys, tokens, certificates and private keys, connection strings with credentials, session cookies. Not even in example form such as `user:password@host`: secret scanners alert on the pattern.
- Payment data: card numbers, CVV, track data (mask as `<REDACTED>`).
- Personal data: names of customers, e-mail addresses, phone numbers, document numbers, full client IP addresses (keep the first two octets if useful: `203.0.x.x`).
- Real transaction, order or document IDs from production: use `<id>` placeholders, unless the team's policy allows them and a case needs them.
- Personal information about team members. Use teams and roles in `who-to-ask.md`.
- Screenshots and other images, unless checked and redacted: they often show names, e-mail addresses, IDs or tokens that a text scan does not find. Keep them in the incident `logs/`; write what they show into `README.md` as text.

## What stays local (git-ignored)
| Folder | Why |
| --- | --- |
| `inbox/`, `inbox/processed/` | Raw material before and after processing (originals are kept, never deleted by the agent) |
| `incidents/*/*/logs/` | Query results and exports, often unredacted |
| `incidents/*/*/outbox/` | Drafts and sent messages, person-specific |
| `outbox/` (top level) | Drafts that span several incidents, such as status summaries |
| `scripts/cache/`, `scripts/logs/` | Raw downloads and script output |

Because these folders are not shared, every finding that matters must be written, redacted, into the incident `README.md` or the wiki; otherwise the rest of the team never sees it.

## Team policy decisions
Decide and record in `docs/wiki/decisions.md`:
- Are internal host names, database names and log index names allowed in the repository? (Usually yes: queries cannot be written without them.)
- Which teams or roles handle escalation? Keep personal contact details outside the kit.
- Which environments may be recorded (often production only, other environments only when a case needs them)?
- Is the repository subject to a compliance scope (payment card, health, personal data)? Then list the extra rules here.

## If something slipped in
Stop, tell a person, remove it from the working tree, and treat the git history as exposed: rotate the secret. Record it in `docs/errors.md` with the rule that prevents it.

## Related
- [Sources and inbox](sources-and-inbox.md), [Incidents](incidents.md)
