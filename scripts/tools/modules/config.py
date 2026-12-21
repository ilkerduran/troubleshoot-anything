"""Load versioned, non-secret preferences. Missing settings keep safe defaults."""

import json
from pathlib import Path

from .common import git, repository

SETTINGS_FILE = Path("scripts/tools/kit.json")
DEFAULTS = {
    "schema_version": 1,
    "monitoring_tools": [],
    "database_engines": [],
    "search_folders": ["docs", "incidents", "queries"],
    "automation": {"search_limit": 12, "context_limit": 8, "stale_days": 30},
    "data_policy": {"flag_ip_addresses": True, "blocked_terms": []},
}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key in kit.json")
        result[key] = value
    return result


def merge(settings, defaults):
    if not isinstance(settings, dict) or settings.keys() - defaults.keys():
        raise ValueError("invalid or unknown field in kit.json")
    result = {}
    for name, default in defaults.items():
        value = settings.get(name, default)
        if type(value) is not type(default):
            raise ValueError(f"invalid type for kit.json field {name}")
        if isinstance(default, dict):
            value = merge(value, default)
        if isinstance(value, list):
            if any(not isinstance(item, str) or not item.strip() for item in value):
                raise ValueError(f"expected nonempty strings in {name}")
            value = list(dict.fromkeys(value))
        result[name] = value
    return result


def load(root, staged=False):
    path = root / SETTINGS_FILE
    source = "{}"
    if staged:
        if not repository(root):
            raise ValueError("this mode requires a Git checkout")
        entry = git(root, "ls-files", "--stage", "--", SETTINGS_FILE.as_posix())
        if entry:
            if len(entry.splitlines()) != 1:
                raise ValueError("resolve conflicts in staged kit.json")
            mode, oid, stage, name = entry.split()
            if mode not in {b"100644", b"100755"} or stage != b"0" or name != SETTINGS_FILE.as_posix().encode():
                raise ValueError("invalid staged kit.json")
            source = git(root, "cat-file", "blob", oid.decode()).decode("utf-8")
    elif any((root / p).is_symlink() for p in (SETTINGS_FILE, *SETTINGS_FILE.parents)):
        raise ValueError("linked kit.json is unsupported")
    elif path.exists():
        source = path.read_text(encoding="utf-8")
    settings = merge(json.loads(source, object_pairs_hook=unique), DEFAULTS)
    if settings["schema_version"] != 1:
        raise ValueError("unsupported schema_version in kit.json")
    folders = settings["search_folders"]
    if not folders or set(folders) - set(DEFAULTS["search_folders"]):
        raise ValueError("search_folders must select docs, incidents or queries")
    for key, value in settings["automation"].items():
        if not 1 <= value <= (36500 if key == "stale_days" else 100):
            raise ValueError(f"out of range kit.json field {key}")
    return settings
