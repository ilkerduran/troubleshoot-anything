# Development and checks

Verified 2026-12-21 against the kit files for kit v2.0. The kit uses Markdown and Git. Optional tools are ripgrep and Python 3.9+ with no external packages. No application build or service configuration is required.

Commands in this kit are written as `python3`. Use the interpreter name of your OS:

| OS | Command | Notes |
| --- | --- | --- |
| macOS, Linux | `python3 scripts/tools/kit.py <command>` | As written |
| Windows | `py -3 scripts/tools/kit.py <command>` | Python launcher from python.org or the Python install manager. Avoid `python3` on Windows: without Python installed it opens the Microsoft Store alias and the agent waits. Disable that alias in *Settings > Apps > Advanced app settings > App execution aliases* if `python` or `python3` hangs. |

The tools read and write UTF-8 and LF line endings on every OS. Where Windows refuses symlinks (no Developer Mode), the tests use a junction instead, so every test runs on every OS.

## Setup and preservation

Use a private working copy for operational data. Follow [Quick start](../../README.md#quick-start-adopting-the-kit) and the [Start the project](method/setup.md). For missing pages, compare the [index](../index.md) with the matching kit version. Restore only missing templates or link equivalent pages. Preserve local content, narrower instructions and history. Record unknowns explicitly. Review permissions before adding any connector.

## Editing the kit

State assumptions before implementation and present ambiguous options. Make narrow changes in the existing style. Define verifiable goals. Preserve evidence and link claims to source files, checks or dated decisions. Apply the [kit neutrality rules](../../README.md#keeping-the-kit-neutral-rules-for-changing-the-kit-itself). Never replace an adopted project page with a kit stub.

## Checks

Fill in team-specific commands on adoption. Record passed, failed, skipped or not run with the evidence. Placeholders are unconfigured.

| Check | When | Command or procedure | Required result |
| --- | --- | --- | --- |
| Setup | First use, resumption or component changes | `python3 scripts/tools/kit.py doctor` and `python3 scripts/tools/kit.py init` | Read the workspace state and preview. Fresh kit is NOT INITIALIZED with Team default. Adopted copy should be READY for basic cases. |
| Kit settings | On setup and after agreed monitoring tool or engine edits | `python3 scripts/tools/kit.py config` then `python3 scripts/tools/kit.py config --apply` to sync [labels](../../scripts/tools/README.md#configuration) | Correct labels, repeat preview shows no update |
| Local changes | During work in Git | `python3 scripts/tools/kit.py check --changed` | No issues in the affected records |
| Consistency | Before integration | `python3 scripts/tools/kit.py check --full` or [manual review](method/continuity.md#lint-periodic-health-check-on-request) | No issues, review reminders assessed |
| Incident views | On adoption or changes to indexing | `python3 scripts/tools/kit.py index` and `python3 scripts/tools/kit.py index --year 2026` (substitute opening year) | Cases match their READMEs |
| Regression tests | Template or script changes | `python3 -B scripts/tools/test_kit.py` | All pass |
| Patch | Before commit | `git diff --cached --check` | No findings |
| Links and indexes | Page or index changes | Resolve relative links and headings, check index coverage and follow each changed row to its detail | No broken paths, missing entries or stale summaries |
| Retrieval | Routing changes | Run [search examples](method/retrieval.md#example-from-the-repository-root) on a matching case or disposable fixture. Check aliases, missing matches and current-state boundaries | Relevant cases and matching indexes found, unrelated details excluded |
| SQL read rules | SQL changes | <engine audit command> | No findings |
| Monitoring headers, status and index | Monitoring library changes | <library audit command> | No findings |
| Sensitive data | Before every commit | `python3 scripts/tools/kit.py scan --staged` plus team checks and manual review of the patch, skipped files and author metadata | No secrets or personal data |

[Project scripts](../../scripts/README.md) use the team's chosen language. List them there. Only the optional [kit tools](../../scripts/tools/README.md) use Python by design. Require read-only defaults, dry runs and confirmation for changes. Never put credentials in files, chat or logged arguments.
