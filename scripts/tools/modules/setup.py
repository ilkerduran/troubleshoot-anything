"""Plan local setup and restore missing starter pages from an approved clean kit."""

from pathlib import Path
import re

from . import catalog, config
from .common import local_file, redirected

VERSION = "2.0"
DIRECTORIES = (
    "docs/wiki", "docs/reference", "docs/solutions", "incidents/_template",
    "queries/monitoring", "queries/sql", "scripts/tools", "inbox",
)
CORE = (
    "AGENTS.md", "docs/index.md", "docs/wiki/overview.md", "docs/wiki/decisions.md",
    "docs/wiki/method/data-handling.md", "docs/errors.md", "incidents/_template/README.md",
)
OPTIONAL = (
    "docs/wiki/method/setup.md", "docs/wiki/handoff.md", "docs/wiki/log.md", "docs/wiki/monitoring.md",
    "docs/wiki/sources.md", "docs/wiki/troubleshooting-playbook.md",
    "docs/reference/applications.md", "docs/reference/databases.md",
    "docs/reference/environments.md", "docs/reference/who-to-ask.md",
    "queries/sql/README.md", "queries/monitoring/README.md", "scripts/README.md",
)
PAGES = CORE + OPTIONAL


def layout(root):
    """Check each ancestor before inspecting a child, including dangling links."""
    missing, issues = [], []
    for name in (*DIRECTORIES, *PAGES, config.SETTINGS_FILE.as_posix()):
        path = Path(name)
        for part in reversed((path, *path.parents)):
            target = root / part
            directory = part != path or name in DIRECTORIES
            if not target.is_symlink() and not target.exists():
                missing.append(name)
                break
            if redirected(root, part) or not (target.is_dir() if directory else target.is_file()):
                issues.append(f"{part.as_posix()}: expected a local {'directory' if directory else 'file'}")
                break
    return missing, list(dict.fromkeys(issues))


def initialize(root, settings, apply=False, templates=None):
    missing, issues = layout(root)
    directories = [name for name in DIRECTORIES if name in missing]
    pending = [name for name in PAGES if name in missing]
    copies = {}
    if templates:
        source = Path(templates).resolve()
        if source == root or not re.search(
                rf"(?m)^Kit version: {re.escape(VERSION)} ", catalog.page(source, "README.md")):
            raise ValueError(f"provide a separate, trusted clean kit version {VERSION}")
        for name in pending:
            if local_file(source, Path(name)):
                copies[name] = (source / name).read_bytes()
    create = directories + list(copies)
    settings_path = config.SETTINGS_FILE.as_posix()
    preview = catalog.sync(root, settings, False)
    update = []
    if settings_path in missing:
        create.append(settings_path)
    elif preview["needs_update"]:
        update.append(settings_path)
    result = {"create": create, "update": update,
              "add_labels": [v for k in ("monitoring_tools", "database_engines")
                             for v in preview[k] if v not in settings[k]],
              "missing_templates": [p for p in pending if p not in copies],
              "issues": issues, "applied": False}
    if not apply or issues or not (create or update):
        return result

    # No replacement of local prose. An interrupted run can be resumed.
    for name in directories:
        (root / name).mkdir(parents=True, exist_ok=True)
    for name, content in copies.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(content)
    if settings_path in create or update:
        if config.load(root) != settings or catalog.sync(root, settings, False) != preview:
            raise ValueError("setup inputs changed, review a fresh init plan")
        catalog.sync(root, settings, True)
    result["applied"] = True
    return result
