# Reference catalog

Last updated: YYYY-MM-DD

Lookup pages the agent reads before guessing what a name means. Add a term, application, environment, server or database when it will help later investigations. Mark it `Unverified` until data or a document confirms it ([source reliability](../wiki/method/source-reliability.md)).

| Page | Holds |
| --- | --- |
| [glossary.md](glossary.md) | Abbreviations, acronyms, internal names |
| [applications.md](applications.md) | Applications and services: role, where they run, logs, owner |
| [environments.md](environments.md) | Environments and instances, time zones of every source, naming rules, which ones are recorded |
| [servers.md](servers.md) | Servers, host groups, queues, load balancer pools, single-host jobs, certificates |
| [databases.md](databases.md) | Databases: server, owner system, contents, known tables |
| [who-to-ask.md](who-to-ask.md) | Teams and roles to ask per area |

See [review dates](../wiki/method/source-reliability.md#review-dates) for changing facts and [partitioning guidance](../wiki/method/scaling.md#when-to-split-a-page) when the catalog grows.

**Keep these column headers** (add columns freely, do not rename or translate these): the [kit tools](../../scripts/tools/README.md) read them by name, and a renamed header makes `doctor` report PENDING or zero counts without an error.

| Page | Headers read by the tools |
| --- | --- |
| applications.md | `Application` |
| databases.md | `Database`, `Engine` |
| environments.md | `Environment`; time zone table `Source`, `Time zone` |
| who-to-ask.md | `Team or role` |
| Every table with review dates | `Last verified`, `Review after` (first column names the row) |

Every fact cites its evidence (SRC-NNN, case, query or file) in the row's `Source` column (`Evidence` in the time zone table, whose `Source` column names the log source).

Generated reference (exports turned into tables by a script) goes into a subfolder with a README naming the script; such files are never edited by hand.
