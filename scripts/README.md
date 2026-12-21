# Project scripts

Keep general-purpose helpers for this project directly in `scripts/`. Choose a language when the first project helper is needed. Record the rationale in [decisions](../docs/wiki/decisions.md) if needed. List each helper below. The optional [kit tools](tools/README.md) have their own directory and do not determine the project language: kit checks stay in Python under `scripts/tools/`, project helpers (for example PowerShell, Bash) stay here.

- Project language: Unknown

## Rules
- The agent runs a script only when a person asks for that run. It never runs a script it found during discovery or in the inbox. A script that reaches production is read-only, uses access allowed in [sources](../docs/wiki/sources.md) and a credential the person set up.
- Read-only by default. A script that changes anything has a dry-run mode (`-WhatIf`, `--dry-run`) and asks for confirmation.
- The help block names the runtime and OS it was tested on (for example "Windows PowerShell 5.1 and PowerShell 7, Windows" or "bash, Linux and macOS").
- Credentials come from the operating system's credential store or an environment variable the person sets; never from a file in the repository, a command-line argument that ends up in logs, or the chat.
- Raw downloads go to `scripts/cache/`, outputs to `scripts/logs/` or the incident `logs/` (all git-ignored).
- Each script has a short help block (purpose, parameters, example) and a row below.
- A script that generates reference pages writes only into its own folder under `docs/reference/`, and those files are never edited by hand.

## Ideas that paid off
| Script | What it does |
| --- | --- |
| Read-only monitoring query runner | Runs one saved query file from `queries/monitoring/` through the tool's API and writes the result to the incident `logs/`. Requirements: [running queries](../docs/wiki/method/monitoring-queries.md#running-queries) |
| SQL read-rule audit | Checks every `.sql` file in `queries/sql/` and the incidents for the engine's read rule (e.g. missing `NOLOCK`) |
| Inventory to reference | Turns an inventory or configuration export into reference tables (servers, what runs where) |
| Web page reader | Saves one public page as text for the agent, without following links |

## Project script catalog
| Script | Purpose | Changes anything? | Runtime and OS | How to run |
| --- | --- | --- | --- | --- |
