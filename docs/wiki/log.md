# Log

Append-only timeline of substantive changes; newest at the bottom. Format: [continuity](method/continuity.md#log-entry).

When older years accumulate, preserve each completed year verbatim in `log/YYYY.md` with working links and keep one link here. Append corrections to the current year.

## [2026-12-21] change | Kit v2.0

- First public release. The 1.x development log was cleared by owner decision; its history stays in Git and in short form in the [changelog](../../CHANGELOG.md).
- From now on kit maintenance findings are recorded in [errors](../errors.md) like any other mistake.
- The skipped symlink test was replaced by a junction fixture on Windows, so all 46 tests run. It revealed two fixed bugs: init accepted a Windows junction, and setup issues showed backslash paths.
- Decisions page cleared for a clean start: the seven 1.x kit design decisions (DEC-20261218-01 to -07) stay in Git history; setup choices kept. Decision entries use a level-3 heading like error entries.
