"""Read only the small set of project records needed for setup and resumption."""

import re
import shutil
import sys

from . import catalog, config, setup
from .common import repository
from .incidents import section

TOPICS = {"Applications", "Environments", "Monitoring", "SQL",
          "Sources", "Scripts", "Escalation", "Roles"}


def filled(value):
    text = value.strip(" `*").casefold()
    return bool(text and "<" not in text and not text.startswith(
        ("unknown", "unverified", "tbd", "todo", "pending", "deferred", "not applicable"))
        and text not in {"none", "n/a", "na", "-"})


def choices(text, issues):
    result = {}
    for row in catalog.records(text, "Setup choice", "Value"):
        key, value = row["Setup choice"], row["Value"]
        allowed = {"Usage mode": ("Team", "Solo"),
                   "Private workspace": ("Confirmed", "Unknown", "Declined")}.get(
                       key, ("Deferred", "Not applicable") if key in TOPICS else ())
        if value not in allowed or key in result:
            issues.append("review invalid or duplicate setup choices in decisions.md")
        else:
            result[key] = value
    return result


def diagnose(root, settings, invalid_settings=False):
    missing, issues = setup.layout(root)
    warnings = []
    if invalid_settings:
        issues.append("invalid scripts/tools/kit.json, review settings before applying changes")
    for name in missing:
        if name in setup.CORE:
            issues.append(f"missing {name}")
        elif name in setup.DIRECTORIES or name == config.SETTINGS_FILE.as_posix():
            warnings.append(f"missing {name}, preview init")
        else:
            warnings.append(f"missing {name}, check for an equivalent page")

    def read(name):
        return catalog.page(root, name)

    def entries(name, column, *others):
        return [r for r in catalog.records(read(name), column, *others) if filled(r[column])]

    system = section(read("docs/wiki/overview.md"), "System")
    identity = bool(system and filled(system.splitlines()[0]) and not system.startswith(("#", ">")))
    decisions = choices(read("docs/wiki/decisions.md"), issues)
    mode = decisions.get("Usage mode", "Team")
    privacy = decisions.get("Private workspace", "Unknown")
    if privacy == "Declined":
        issues.append("use a private workspace before recording project data")

    apps = entries("docs/reference/applications.md", "Application")
    databases = entries("docs/reference/databases.md", "Database", "Engine")
    environments = entries("docs/reference/environments.md", "Environment")
    roles = entries("docs/reference/who-to-ask.md", "Team or role")
    escalation = entries("docs/wiki/troubleshooting-playbook.md", "Severity", "Escalate to (team or role)")
    sources = entries("docs/wiki/sources.md", "Source", "Allowed")
    if any(not filled(r["Allowed"]) for r in sources):
        warnings.append("confirm missing source permissions before access")
    labels = catalog.discovered(root, settings)
    for key, values in labels.items():
        saved = {v.casefold() for v in settings[key]}
        found = {v.casefold() for v in values}
        if found - saved and not invalid_settings:
            warnings.append(f"{key}: preview config to save new labels")
        if saved - found:
            warnings.append(f"{key}: saved labels absent from catalogs, review before removal")

    engines = {v.casefold() for v in labels["database_engines"]}
    rules = entries("queries/sql/README.md", "Engine", "Read rule")
    covered = {r["Engine"].casefold() for r in rules if filled(r["Read rule"])}
    sql = "PENDING"
    if databases or engines:
        sql = "RECORDED"
        if not engines or engines - covered or any(
                r["Engine"].casefold() not in covered for r in databases):
            sql = "NEEDS SETUP"
            warnings.append("confirm each database engine and its SQL read rule before querying")

    tools = labels["monitoring_tools"]
    zones = entries("docs/reference/environments.md", "Source", "Time zone")
    timed = {r["Source"].casefold() for r in zones if filled(r["Time zone"])}
    if ({t.casefold() for t in tools} - timed and
            not (len(tools) == 1 and any(s.startswith("monitoring tool") for s in timed))):
        warnings.append("confirm monitoring time zones before comparing timestamps")

    counts = {"applications": len(apps), "databases": len(databases),
              "environments": len(environments), "monitoring_tools": len(tools),
              "database_engines": len(engines), "sources": len(sources), "roles": len(roles)}
    language = re.search(r"(?m)^- Project language: (.+)$", read("scripts/README.md"))
    capabilities = {
        "Applications": "RECORDED" if apps else "PENDING",
        "Environments": "RECORDED" if environments else "PENDING",
        "Monitoring": "RECORDED" if tools else "PENDING",
        "SQL": sql,
        "Sources": "REVIEW PERMISSIONS" if sources else "DISABLED",
        "Scripts": "RECORDED" if language and filled(language[1]) else "PENDING",
        "Escalation": "RECORDED" if any(filled(r["Escalate to (team or role)"])
                                      for r in escalation) else "PENDING",
        "Roles": "RECORDED" if roles else ("OPTIONAL" if mode == "Solo" else "PENDING"),
    }
    for key, value in decisions.items():
        if key in capabilities:
            if capabilities[key] in ("PENDING", "OPTIONAL", "DISABLED"):
                capabilities[key] = value.upper()
            else:
                warnings.append(f"{key}: reconcile setup choice with existing records")

    adopted = bool(re.search(r"(?m)^Started from kit version \d+\.\d+ on \d{4}-\d\d-\d\d",
                             read("CHANGELOG.md")))
    started = (adopted or identity or privacy != "Unknown" or mode == "Solo" or any(counts.values())
               or any(key in capabilities for key in decisions) or
               any(settings[k] for k in labels) or "RECORDED" in capabilities.values())
    if issues:
        state, action = "BLOCKED", issues[0]
    elif not identity:
        state = "PARTIAL" if started else "NOT INITIALIZED"
        action = "identify the system or an alias in overview.md"
    elif privacy != "Confirmed":
        state, action = "PARTIAL", "confirm private storage before saving operational data"
    else:
        state, action = "READY", "start a case or extend the project when needed"

    return {"workspace": state, "usage_mode": mode, "system_recorded": identity,
            "private_workspace": privacy, "next_step": action,
            "runtime": {"python": sys.version.split()[0], "git": bool(shutil.which("git")),
                        "checkout": repository(root)}, "counts": counts,
            "capabilities": capabilities, "issues": issues, "warnings": warnings}
