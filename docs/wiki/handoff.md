# Handoff

Updated 2026-12-21. Replace this kit note on adoption. Use [active cases](../../incidents/README.md#active-incidents) and [open items](pending-work.md#open) for operational work.

## Current task

Kit v2.0 is the first public release ([changelog](../../CHANGELOG.md)). Say [Start the project](method/setup.md) for resumable Team (default) or Solo setup with [doctor and init](../../scripts/tools/README.md#setup-and-recovery). The kit runs the same on Windows, macOS and Linux, also as a subfolder of a larger Git repository. The starter has no incidents or indexed errors. Automatic upgrade and migration tooling remains deferred.

## Blockers

No known kit blocker. Real storage privacy and source permissions require human confirmation. Custom document formats may need manual review.

## Validation

On 2026-12-21, all 46 [regression tests](../../scripts/tools/test_kit.py) passed on Windows and macOS (Apple Silicon) for v2.0. The `check`, `scan` and `doctor` commands reported no issues on either platform. Linux remains untested.

## Next concrete action

In a fresh private copy, say **Start the project**. For an existing 1.x installation, follow [Upgrading from 1.x](../../CHANGELOG.md#upgrading-from-1x) and review any warnings before adopting the changes.
