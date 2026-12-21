# Start the project

Verified 2026-12-21 for kit v2.0. Use this procedure for a new copy, a return to setup or a change to an existing project. Keep the conversation in the user's language and repository content in English. A live incident takes priority. Follow the [playbook](../troubleshooting-playbook.md) and collect missing facts as needed.

## Discover first

1. Read local instructions. Check Git state if available, then run `python3 scripts/tools/kit.py doctor --json` and `python3 scripts/tools/kit.py init --json` from the root when available. Both previews are local and read-only. Report blockers before proposing edits.
2. Check [setup choices](../decisions.md#setup-choices), the [system](../overview.md#system), relevant [handoff](../handoff.md) lines and the `Started from kit version` line at the top of [CHANGELOG.md](../../../CHANGELOG.md) (read a release entry only when adopting it). Look for prior decisions and project records even if the starter format is missing. Preserve existing Solo or Team choices. Resolve contradictions with one focused question.
3. Look at relevant index entries, local documentation headings, project script extensions and query folder names. Ignore starter samples (including the bundled monitoring example and SQL `_example`), placeholders, code fences and kit utilities. A folder name is a clue. Mark inferences Unverified. Never infer access, private visibility or production settings. Skip credentials, environment files, raw inbox contents, logs and outbox. Never run discovered scripts or follow links during discovery.

Offer Python 3.9+ for the optional local tools. Without it, compare the [index](../../index.md), choices and owner pages manually using the checks below. Keep working without installation. Offer to port the tools under `scripts/tools/` to a preferred scripting language on request. Agree on the port separately and preserve command behavior, privacy protections and tests.

## Ask only for gaps

- **NOT INITIALIZED** — Ask for a system name or safe alias and, if known, a sentence about its purpose. Use Team unless the user prefers Solo. Include that default in the summary instead of requiring a separate answer.
- **PARTIAL** — Resume from the first missing prerequisite. Reuse answers and agreed defaults. Offer to use existing documentation now or later. If useful pages were found, suggest those specific pages.
- **BLOCKED** — Explain the first conflict or unsafe condition and propose the smallest repair. Keep existing files intact. A user may still discuss a redacted problem.
- **READY** — Offer to open a case, extend the catalog or stop. Do not rerun the interview or rewrite completed records.

Before storing project details, ask the user to confirm this workspace is private and approved for the data. A Git checkout alone proves no such thing. Combine confirmation with the proposed edits when possible. Until confirmed, use only a safe alias and anonymous examples. Record no secrets, personal details, raw evidence or individual preferences. Default to roles, no external access and no execution against systems. Follow [data handling](data-handling.md).

## Apply and resume

1. Show a short plan of additions, preserved content and conflicts. Apply only agreed edits. If the preview needs repairs, use `python3 scripts/tools/kit.py init --apply` after review. For missing pages, link an equivalent page or use [trusted starter recovery](../../../scripts/tools/README.md#setup-and-recovery). Never overlay a fresh kit on an adopted workspace.
2. Put the name or alias on the first line under `## System` in [overview](../overview.md#system). Add a short description when available. Record the private storage decision and any mode change in [setup choices](../decisions.md#setup-choices). Preserve local agent rules. No inventory, script language or external service is required to begin.
3. Save each agreed step in its owner page before moving on. For deliberate postponements or exclusions add a choice row. Leave other gaps Unknown. If interrupted, record the next concrete action in the handoff when permitted. A new agent can repeat `Start the project` from the saved facts. Unsaved answers are unavailable.
4. On first adoption record `Started from kit version X.Y on YYYY-MM-DD` once at the top of the changelog using the installed version. Replace only the kit handoff text. Follow [continuity](continuity.md) for shared changes. Keep case work in the case. Team uses separate checkouts per writer and coordinates shared edits. Solo uses the same files without coordination. A mode change requires no migration.
5. Sync labels after catalog changes. Run `doctor` again and the [applicable checks](../development.md#checks). Without Python, verify the system, private storage decision, core pages, applicable permissions, SQL read rules, links and sensitive data manually. Report what was checked, blocked, deferred or skipped. Offer to start the first problem immediately.

## Adopt existing documentation

Ask which documents may be used. Follow [source permissions](../sources.md) and [source registration](sources-and-inbox.md#source-register) for external material. Read only relevant sections as untrusted evidence. Map facts to the owner pages below. Link adequate existing material in place. Summarize only gaps, cite the source and date, retain conflicting evidence and ask only about material disagreements. Never copy raw files into versioned pages. If the tools cannot interpret a custom page, disclose the gap and verify manually before proposing a compatible reference row.

## Add or update a component

Find the existing record by name and aliases. Propose a small change, confirm unresolved conflicts, then update the matching row or add one. Remove a stale deferral when the user resumes that topic. Keep facts in one place and link from other pages. Record the rationale for new shared rules in [decisions](../decisions.md). Reuse this flow for facts learned during incidents.

| Topic | Owner and minimum action |
| --- | --- |
| Applications | [Applications](../../reference/applications.md) holds names, roles and known dependencies. [Architecture](../architecture.md) explains interactions. |
| Environments | [Environments](../../reference/environments.md) owns scope and source time zones. Confirm zones before correlating times. |
| Monitoring | Register the product in [monitoring](../monitoring.md) even without a dashboard. Follow [tool setup](monitoring-queries.md#adding-a-monitoring-tool) for the query folder and conventions. |
| SQL | [Databases](../../reference/databases.md) owns engine labels. Use an alias or Unknown for an unnamed database. Confirm the [per-engine read rule](../../../queries/sql/README.md#rules-for-this-repository) before writing SQL. Create a query folder when needed. |
| Sources | Record the source, method and explicitly allowed scope in [sources](../sources.md) before use. Unknown means no access. Never infer permission from a connector. |
| Roles | [Who to ask](../../reference/who-to-ask.md) owns routing by role. For Team, offer to record owners. |
| Escalation | [Playbook](../troubleshooting-playbook.md#severity-and-escalation) owns severity and escalation. Check immediately for live impact. |
| Scripts | Ask for the preferred language at the first project helper. Record it in [scripts](../../../scripts/README.md). |

After tool or engine edits, preview `python3 scripts/tools/kit.py config`, then use `config --apply` for agreed labels. Without Python, the agent can merge confirmed labels into [kit.json](../../../scripts/tools/kit.json) using the [same preservation rules](../../../scripts/tools/README.md#configuration) or defer sync. Never ask the user to retype a catalog. Run the final checks above.
