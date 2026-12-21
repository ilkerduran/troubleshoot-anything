"""Case headers and stable views for current and legacy workspaces."""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re

ACTIVE = {"open", "investigating", "blocked", "mitigated"}
STATES = ACTIVE | {"resolved", "closed"}
LEVELS = {"quick", "standard", "major"}
FIELDS = {"id", "status", "opened", "updated", "severity", "environment",
          "component", "pattern_key"}
CASE_NAME = re.compile(r"(\d{4}-\d{2}-\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)")
ERROR_ID = re.compile(r"\bERR-\d{8}-\d{3}\b")


@dataclass
class Case:
    path: Path
    fields: dict
    errors: list


def iso(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(value)


def capture(pattern, text, default="Unknown"):
    match = re.search(pattern, text, re.M)
    return match.group(1).strip() if match else default


def metadata(text, folder):
    """Parse only the template's flat tokens or the original Markdown header."""
    if not text.startswith("---\n"):
        header = text.split("\n## ", 1)[0]
        return dict(id=folder, opened=capture(r"^- Opened: ([\d-]+)", header),
                    status=capture(r"\| Status: (\w+)", header),
                    severity=capture(r"^- Severity: (\d+)", header),
                    environment=capture(r"^- Environment / instance: ([^,\n]+)", header),
                    component=capture(r"^- Area / pattern key: ([^,\n]+)", header),
                    pattern_key=capture(r"^- Area / pattern key: .*?`([^`\n]+)`", header))

    block, delimiter, _ = text[4:].partition("\n---\n")
    if not delimiter:
        raise ValueError("unclosed metadata")
    fields = {}
    for line in block.splitlines():
        key, sep, value = line.partition(": ")
        if key in fields or key not in FIELDS | {"level"} or not sep:
            raise ValueError("unknown or repeated metadata key, or missing ': '")
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_./-]*", value):
            raise ValueError(f"invalid {key}, expected a plain token")
        fields[key] = value
    missing = FIELDS - fields.keys()
    if missing:
        raise ValueError("missing " + ", ".join(sorted(missing)))
    if fields.get("level", "standard") not in LEVELS:
        raise ValueError("invalid level, expected quick, standard or major")
    if not re.fullmatch(r"INC-\d{8}-[a-z0-9]+(?:-[a-z0-9]+)*", fields["id"]):
        raise ValueError("invalid incident ID")
    if fields["id"].split("-")[1] != fields["opened"].replace("-", ""):
        raise ValueError("ID date differs from opened")
    if iso(fields["updated"]) < iso(fields["opened"]):
        raise ValueError("updated precedes opened")
    if fields["pattern_key"] != "Unknown" and not re.fullmatch(
            r"[\w.-]+/[\w.-]+", fields["pattern_key"]):
        raise ValueError("invalid pattern_key")
    return fields


def collect(root, issues):
    cases = []
    ids = set()
    if (root / "incidents").is_symlink():
        issues.append("linked incidents directory")
        return cases
    for folder in sorted((root / "incidents").glob("[0-9][0-9][0-9][0-9]/*")):
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        path = folder / "README.md"
        rel = path.relative_to(root)
        try:
            if folder.parent.is_symlink() or folder.is_symlink() or path.is_symlink():
                raise ValueError("linked incident paths are unsupported")
            match = CASE_NAME.fullmatch(folder.name)
            if not match or folder.name[:4] != folder.parent.name:
                raise ValueError("invalid case folder or year")
            # IDs and cross-references live above the first body section.
            with path.open(encoding="utf-8") as source:
                header = []
                for line in source:
                    if line.startswith("## "):
                        break
                    header.append(line)
            text = "".join(header)
            fields = metadata(text, folder.name)
            if iso(fields["opened"]).isoformat() != match[1]:
                raise ValueError("opening date differs from folder")
            if fields["status"] not in STATES:
                raise ValueError("invalid status")
            if fields["severity"] not in {"1", "2", "3", "4", "Unknown"}:
                raise ValueError("invalid severity")
            if fields["id"] in ids:
                raise ValueError("duplicate incident ID")
            ids.add(fields["id"])
            related = capture(r"^- Related: (.*)$", text, "")
            cases.append(Case(rel, fields, sorted(set(ERROR_ID.findall(related)))))
        except (OSError, ValueError) as exc:
            issues.append(f"{rel.as_posix()}: {exc}")
    return cases


def selected(cases, year):
    return [case for case in reversed(cases)
            if (case.fields["opened"][:4] == year if year else case.fields["status"] in ACTIVE)]


def render(cases):
    print("| Incident | Level | Status | Severity | Environment | Component | Pattern | Errors |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for f in cases:
        link = f"[{f['id']}]({f['path']})"
        values = [f[k].replace("|", r"\|") for k in
                  ("status", "severity", "environment", "component", "pattern_key")]
        print("| " + " | ".join([link, f.get("level", "standard"), *values, ", ".join(f["errors"])]) + " |")


def rows(text):
    for line in text.splitlines():
        if line.startswith("| ") and not line.startswith("| ---"):
            yield [v.strip() for v in re.split(r"(?<!\\)\|", line.strip("|"))]


def section(text, heading):
    """Extract a level-two section, excluding instructions in HTML comments."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    body = ("\n" + text).partition(f"\n## {heading}\n")[2].split("\n## ", 1)[0].strip()
    return "" if body.lower().startswith(("<", "unknown", "todo", "tbd")) else body
