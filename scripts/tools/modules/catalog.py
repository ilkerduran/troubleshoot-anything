"""Derive shared tool labels from the project's structured Markdown tables."""

import json
from pathlib import Path
import re
import tempfile

from . import config
from .common import local_file
from .incidents import rows
from .security import categories


def page(root, name):
    path = Path(name)
    if not local_file(root, path):
        return ""
    text = (root / path).read_text(encoding="utf-8")
    return re.sub(r"<!--.*?(?:-->|\Z)|^(```|~~~).*?(?:^\1[^\n]*|\Z)", "",
                  text, flags=re.S | re.M)


def records(text, *columns):
    for table in re.findall(r"(?m)(?:^\| [^\n]*(?:\n|$))+", text):
        lines = rows(table)
        header = next(lines, [])
        if not all(name in header for name in columns):
            continue
        for row in lines:
            if len(row) == len(header):
                yield dict(zip(header, row))


def cells(root, name, column, purpose=None):
    for record in records(page(root, name), column):
        if not purpose or record.get("Purpose", "").casefold() == purpose:
            yield record[column]


def discovered(root, settings):
    sources = {
        "monitoring_tools": [
            cells(root, "docs/wiki/overview.md", "Tool", "monitoring / logs"),
            cells(root, "docs/wiki/monitoring.md", "Tool"),
        ],
        "database_engines": [
            cells(root, "docs/wiki/overview.md", "Tool", "databases"),
            cells(root, "docs/reference/databases.md", "Engine"),
        ],
    }
    result = {}
    for key, tables in sources.items():
        values = {}
        for table in tables:
            for cell in table:
                if any(categories(cell, settings["data_policy"])):
                    continue
                for item in re.split(r"[,;]", cell):
                    label = item.strip(" `*")
                    folded = label.casefold()
                    if folded in {"none", "unknown", "unverified", "tbd", "n/a", "na",
                                  "deferred", "not applicable", "pending"}:
                        continue
                    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9 ._+#-]{0,63}", label):
                        values.setdefault(folded, label)
        result[key] = [values[k] for k in sorted(values)]
    return result


def labels(root, settings, remove_tool=None, remove_engine=None):
    result = discovered(root, settings)
    for key, remove in (("monitoring_tools", remove_tool), ("database_engines", remove_engine)):
        saved = settings[key]
        known = {value.casefold() for value in saved}
        if remove is not None:
            if remove.casefold() in {v.casefold() for v in result[key]}:
                raise ValueError("remove the label from its catalog first")
            if remove.casefold() not in known:
                raise ValueError("label is not in the saved settings")
            saved = [v for v in saved if v.casefold() != remove.casefold()]
        # A partial catalog can establish additions, never deletions.
        result[key] = saved + [v for v in result[key] if v.casefold() not in known]
    return result


def sync(root, settings, apply, remove_tool=None, remove_engine=None):
    derived = labels(root, settings, remove_tool, remove_engine)
    path = root / config.SETTINGS_FILE
    updated = {**settings, **derived}
    changed = not path.exists() or updated != settings
    if apply and changed:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         delete=False) as handle:
            temp = Path(handle.name)
        try:
            temp.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            if (config.load(root) != settings or
                    labels(root, settings, remove_tool, remove_engine) != derived):
                raise ValueError("settings or catalog changed during sync, review and retry")
            if path.exists():
                temp.chmod(path.stat().st_mode & 0o777)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    return {**derived, "needs_update": changed and not apply, "written": changed and apply}
