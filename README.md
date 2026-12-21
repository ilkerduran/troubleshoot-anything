# Troubleshoot Anything

Kit version: 2.0 (2026-12-21); changes in [CHANGELOG.md](CHANGELOG.md).

Troubleshoot Anything helps people and AI agents investigate production problems together. It works with web applications, services, databases, message queues, batch jobs and infrastructure.

Start each incident with one README. Record evidence where it belongs, add documents as needed and share reusable findings in the wiki. The next person can continue from the repository without previous chats.

Download or clone the kit into a private workspace. Open the folder with your AI agent and say

> **Start the project**

Use the same words to continue later. A system name or alias is enough to get started. The agent checks what is already known and asks only for gaps. [Quick start](#quick-start-adopting-the-kit)

## What is in the kit
- **Agent rules** ([AGENTS.md](AGENTS.md)): reading order, working method, data handling, what the agent may and may not do.
- **Method pages** ([docs/wiki/method/](docs/wiki/method/)): how incidents, error memory, sources, monitoring queries, SQL, communication and continuity work. These pages are generic and stay true in any project.
- **AI prompts** ([docs/prompts.md](docs/prompts.md)): ready commands grouped by phase (setup, daily, incident, knowledge, maintenance), such as "Open an incident", "Mitigate now", "Process the inbox" and "Close an incident". They are a general, agent-neutral framework in plain text; each team can convert them into the format its agent uses (slash commands, skills, custom instructions, saved prompts).
- **Project pages to fill in** ([docs/wiki/](docs/wiki/), [docs/reference/](docs/reference/)): overview, architecture, playbook, known issues, glossary, environments, applications, servers, databases, who to ask. They start as stubs. Keep the reference column headers: the tools read them by name ([reference catalog](docs/reference/README.md)).
- **Templates**: incident document set ([incidents/_template/](incidents/_template/)), error entry ([docs/errors.md](docs/errors.md)), [decision entry](docs/wiki/method/continuity.md#decision-entry), monitoring and SQL query headers.

## Reading only what a task needs

[AGENTS.md](AGENTS.md) routes each task. For general discussion, no additional files are required. For a known incident, open its current state and matching pending items. For a new symptom, search indexes before opening individual records. Expand the search if evidence is missing or contradictory. See [search examples](docs/wiki/method/retrieval.md) and the [full directory](docs/index.md).

## How much to document

The agent selects a [documentation level](docs/wiki/method/incidents.md#documentation-levels) independently of severity. A **Quick** case can be opened and verified in a single README. A **Standard** investigation records the fix in a separate solution. **Major** incidents also require an executive summary, a timeline and a hypothesis table. Add questions, queries and drafts only when needed. Keep the same ID as the investigation grows.

## Local tools

The [incident template](incidents/_template/README.md) gives each new case a stable ID. Existing case folders remain usable. Use the optional [local tools](scripts/tools/README.md) from the root with Python 3.9+.

```sh
python3 scripts/tools/kit.py status                          # totals across cases
python3 scripts/tools/kit.py search "queue backlog" --limit 5 # find candidate files
python3 scripts/tools/kit.py index                           # active cases
python3 scripts/tools/kit.py check --full                    # links, headers, review dates
python3 scripts/tools/kit.py scan --staged                   # secrets and personal data before a commit
```

On Windows use `py -3` instead of `python3` ([why](docs/wiki/development.md)). To resume one case, use `python3 scripts/tools/kit.py context <incident-id>` with an ID from the index. Add `--json` for structured output. The [manual workflow](docs/wiki/method/scaling.md#choose-a-view) works without Python.

## Requirements
- Use a private working copy with restricted access for project information. Keep secrets, personal details and raw evidence out of version control.
- Use an agent that can read and edit local files. If it does not load project instructions, or the kit sits inside another repository whose instructions load first, say `Read AGENTS.md and start the project.`
- **Python 3.9+ is recommended and optional.** The supplied tools use only the standard library. The agent can follow the same [setup steps](docs/wiki/method/setup.md) manually. You can also ask it to rewrite the tools under `scripts/tools/` in a scripting language you prefer. This is a separate task. Choose the language for your own scripts when you need one.
- Evidence access can wait until a case requires it. People can run saved queries and provide results. Approve [sources and permissions](docs/wiki/sources.md) before external access.

## Quick start (adopting the kit)
1. Open a private copy and say **Start the project**. For an existing repository, preserve local instructions, indexes and records. Review overlapping files before copying anything.
2. Give the system a name or safe alias. Add a description if known. **Team** is the default. Say **Solo** to work alone. Offer existing documents if useful, or skip them.
3. Review the short plan and confirm private storage before saving real project information. The agent prepares missing items, records your choices and checks readiness. Unknowns can wait.
4. Describe your first problem. Later, ask to [add or update a component](docs/prompts.md#add-or-update-a-component), import approved documents or run a setup review. To upgrade an existing copy follow [the release steps](CHANGELOG.md#upgrading-an-existing-copy).

Keep personal preferences in each person's agent configuration.

## Working alone or with a team

One person can use a single checkout and the existing prompts. When several people use their own agents in one repository, give each agent a separate checkout and coordinate edits to the same incident. See [parallel work](docs/wiki/method/continuity.md#parallel-work) and the [upgrade guide](CHANGELOG.md#upgrading-an-existing-copy).

## Folder layout
| Path | What lives there | In git |
| --- | --- | --- |
| `AGENTS.md` | Rules for every agent and person working in the repository; read first | yes |
| `.gitignore`, `.gitattributes` | Local-only folders; line-ending normalisation (LF in git) | yes |
| `CHANGELOG.md` | Kit versions and what changed; in your copy, note which kit version you started from | yes |
| `docs/index.md` | Entry point: links to every page | yes |
| `docs/prompts.md` | Ready AI prompts by phase (setup, daily, incident, knowledge, maintenance); generic, convertible to any agent's format | yes |
| `docs/errors.md` | Searchable index by cause with links to evidence and recurrences | yes |
| `docs/wiki/method/` | Generic method pages (the part of the kit you normally do not change) | yes |
| `docs/wiki/` | Project pages: overview, architecture, troubleshooting playbook, monitoring, known issues, lessons learned, decisions, handoff, pending work, sources, log | yes |
| `docs/reference/` | Lookup catalog: glossary, applications, environments, servers, databases, who to ask | yes |
| `docs/solutions/` | Longer investigations and verified, reusable fixes | yes |
| `incidents/<YYYY>/<YYYY-MM-DD>-<slug>/` | Start with the case README. Add supporting files on demand. | yes |
| `incidents/*/*/logs/` | Query results and exports the person drops for the agent (may be unredacted) | **no** |
| `incidents/*/*/outbox/` | Drafts and sent texts of e-mails and messages (person-specific) | **no** |
| `outbox/` | Drafts that span several incidents, such as status summaries (person-specific) | **no** |
| `queries/monitoring/<tool>/` | Reusable monitoring queries per tool (`splunk/`, `elastic/`, `loki/`, `kusto/` ...): `base/` (created when first used) and `templates/` | yes |
| `queries/sql/<database>/` | Reusable database queries and scripts, one folder per database; the same `queries/monitoring/` + `queries/sql/` shape is used inside an incident when it needs queries ([queries](queries/README.md)) | yes |
| [scripts/](scripts/README.md) | Project helpers in the scripting language chosen by the team | yes |
| [scripts/tools/kit.json](scripts/tools/kit.json) | Shared preferences for search, reporting and data checks | yes |
| [scripts/tools/](scripts/tools/README.md) | Optional Python tools and regression tests supplied with the kit | yes |
| `scripts/cache/`, `scripts/logs/` | Raw downloads and script output | **no** |
| `inbox/` | Local drop folder for raw files from people (exports, attachments, scripts); processed originals move to `inbox/processed/` | **no** (README only) |

Deployment records are deliberately not part of the kit: they are a process of their own. Add a folder for them only if your team decides to.

## How the pieces work together
```
person drops material  ->  inbox/                    -> facts to wiki/reference (with a source ID), SQL to queries/sql/, original to inbox/processed/
new problem            ->  incidents/<YYYY>/<case>/README.md -> targeted queries if needed
failure or mistake     ->  docs/errors.md            -> searched by pattern key before the next diagnosis
problem solved         ->  README.md or Solution.md  -> share only new, reusable findings
substantive work ends  ->  update changed case state and affected shared records
```

## Governance
- The kit grants no permissions. The agent does not commit, push, deploy, change production, run scripts or queries against systems, send e-mails or chat messages, or update tickets unless a person asks for that action explicitly.
- The agent drafts; people decide and send.
- Agree in the team who owns `AGENTS.md`: a rule changes there first, then everywhere else.

## Keeping the kit neutral (rules for changing the kit itself)
These rules apply to the kit as it is published. In your own copy you will add your own system's facts; that is the purpose of the copy (still no secrets or personal data, see [data handling](docs/wiki/method/data-handling.md)).
- No company, product, team or person names; no host names, IP addresses, internal URLs, ticket numbers, real IDs or dates of real incidents.
- Examples use placeholders: `<system>`, `<app>`, `<database>`, `<index>`, `app-a`, `db-orders`, `example.com`.
- A lesson enters the kit only in a generalised form (what to do, why), never as a story about a real case.
- English only. Keep pages short; link instead of repeating.
- Record kit changes in [CHANGELOG.md](CHANGELOG.md). Each release includes adoption or upgrade steps and a way to verify the result. State explicitly when no action is required.
