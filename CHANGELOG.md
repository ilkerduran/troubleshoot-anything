# Changelog

Versions of the troubleshoot-anything kit. Newest first.

Version scheme `MAJOR.MINOR`: `MINOR` +1 for a new or changed page, template, prompt or rule; `MAJOR` +1 for a layout or format change that needs a migration (steps in the entry).

**In your copy:** add "Started from kit version X.Y on YYYY-MM-DD" at the top and use the entries to decide which later changes to take over.

## Upgrading an existing copy

Find the last version adopted in your copy. Follow the later releases from oldest to newest, skipping changes already applied. Preserve local rules, project data and history. After verification, record the version, date and any deferred steps. For a fresh copy, follow the [quick start](README.md#quick-start-adopting-the-kit) once.

## 2.0 (2026-12-21)

First public release. No format change from the internal 1.x versions; the major number marks the public start.

What changed since 1.0 (internal releases, in short):

- 1.1–1.3: task routing and search before reading; stable case IDs and headers; parallel work; Quick, Standard and Major documentation levels; kit tools separated from project scripts.
- 1.4–1.5: `kit.py` search, context, status, index, check and scan; shared settings in `kit.json`; **Start the project** with doctor and init; Team (default) or Solo.
- 1.6–1.7: Windows, macOS and Linux (`py -3` on Windows); works as a subfolder of a larger Git repository; section routing for lower token use; inbox originals kept in `inbox/processed/`; UTC timelines; reopen-or-new-case rule; safer SQL change scripts.
- 2.0: full review of AGENTS.md, README, prompts, templates, query and script READMEs and reference pages. `check` validates link anchors and AGENTS.md routes. Reference tables carry `Source` and review dates; certificates remind before expiry. Top-level `outbox/` for cross-incident drafts. `init` also refuses a Windows junction, and the link tests use a junction where symlinks need a privilege, so no test is skipped. Kit maintenance findings now go to `docs/errors.md`. The log, error register and decisions start empty; the 1.x design decisions stay in Git history.

### First installation

1. Copy the kit into a private Git repository. Preserve any existing project instructions and documentation.
2. Open it with your AI agent and say **Start the project** ([setup](docs/wiki/method/setup.md)).
3. Record the starting version and date at the top of this file. Run `kit.py check --full` if Python is available.

### Upgrading from 1.x

Replace the kit-owned files (`AGENTS.md` merged with your local additions, `docs/wiki/method/`, `docs/prompts.md`, `docs/reference/README.md`, `incidents/_template/`, the `queries/` and `scripts/` READMEs, `scripts/tools/`) and keep your project pages, cases, queries and `kit.json`. New reference columns are optional; the tools read columns by name. Run `kit.py check --full` and fix any broken anchors it reports.

## 1.0 (2026-12-18)

First internal release: agent rules, method pages, one `queries/` structure, incident template, project and reference stubs, ready prompts.
