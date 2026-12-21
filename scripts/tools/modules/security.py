"""Heuristic local scan. Findings never contain matching lines or values."""

import ipaddress
import os
from pathlib import Path
import re

from .common import changes, git, local_file, paths, private, repository, walk
from .config import SETTINGS_FILE

RULES = {
    "private-key": re.compile(r"-----BEGIN (?:[\w-]+ )*PRIVATE KEY-----"),
    "token": re.compile(r"\b(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-|AKIA)[a-zA-Z0-9_-]{16,}"),
    "credential": re.compile(
        r"""(?ix)(?:\b(?:password|passwd|pwd|api[_-]?key|access[_-]?token|auth[_-]?token|
        client[_-]?secret|secret|accountkey|connection[_-]?string|token)\b["']?\s*[:=]\s*["']?
        (?!<|\$|None\b|null\b|false\b|true\b|[\w.]+\()[^\s"'<>;,]{4,}|
        \bbearer\s+[a-z0-9._~+/-]{10,}|[a-z][a-z0-9+.-]*://[^\s/:]+:[^\s@]+@)"""),
    "email": re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b"),
    "home-path": re.compile(r"(?i)(?:/(?:users|home)/|[a-z]:[\\/]users[\\/])[^\s/\\<>]+"),
    "phone": re.compile(r"(?<![\w-])(?:\+\d{1,3}[ .-]?)?(?:\(\d{2,4}\)|\d{2,4})[ .-]?"
                        r"\d{3,4}[ .-]?\d{3,4}(?:[ .-]?\d{1,4})?(?![\w-])"),
}
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
IP = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")


def luhn(text):
    digits = [int(c) for c in text if c.isdigit()][::-1]
    if len(set(digits)) == 1:
        return False
    return sum(d if i % 2 == 0 else d * 2 - (9 if d > 4 else 0)
               for i, d in enumerate(digits)) % 10 == 0


def categories(line, policy):
    for name, rule in RULES.items():
        for match in rule.finditer(line):
            if name == "phone":
                number = match[0]
                if re.fullmatch(r"\d{4}-\d\d-\d\d(?: \d\d)?|\d{8}-\d{2,3}", number):
                    continue
                count = sum(c.isdigit() for c in number)
                if not 10 <= count <= 15 and not (number.startswith("+") and count >= 8):
                    continue
            yield name
            break
    if any(luhn(m[0]) for m in CARD.finditer(line)):
        yield "payment-card"
    if policy["flag_ip_addresses"]:
        for match in IP.finditer(line):
            try:
                ipaddress.IPv4Address(match[0])
            except ValueError:
                continue
            yield "ip-address"
            break
    if any(term.casefold() in line.casefold() for term in policy["blocked_terms"]):
        yield "policy-term"


def safe_text(text, policy):
    return "\n".join("[redacted]" if any(categories(line, policy)) else line
                     for line in text.splitlines())


def redact(value, policy):
    if isinstance(value, str):
        return safe_text(value, policy)
    if isinstance(value, dict):
        return {key: redact(item, policy) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item, policy) for item in value]
    return value


def staged_blobs(root):
    entries = {}
    for entry in git(root, "ls-files", "-s", "-z").split(b"\0"):
        if entry:
            info, name = entry.split(b"\t", 1)
            mode, oid, _ = info.split()
            entries[Path(os.fsdecode(name))] = (mode, oid.decode())
    return entries


def scan(root, policy, selected=None, staged=False):
    """Use index object IDs for staged checks, even with a dirty working tree."""
    findings = []
    skipped = 0
    checked = 0
    if staged:
        names = changes(root, staged=True)
        entries = staged_blobs(root)
        names &= entries.keys()
    elif selected is not None:
        names = selected
    elif repository(root):
        names = paths(root, "ls-files", "--cached", "--others", "--exclude-standard")
    else:
        names = set(walk(root, ["."]))
        if local_file(root, Path("inbox/README.md")):
            names.add(Path("inbox/README.md"))

    for path in sorted(names):
        if not staged and not local_file(root, path):
            skipped += 1
            continue
        label = safe_text(path.as_posix(), policy)
        if private(path) or path.name == ".env" or path.suffix.lower() in {".log", ".pfx", ".p12"}:
            findings.append({"path": label, "line": 0, "rule": "local-only-file"})
            continue
        if staged:
            mode, oid = entries[path]
            if mode not in {b"100644", b"100755"}:
                skipped += 1
                continue
            data = git(root, "cat-file", "blob", oid)
        else:
            data = (root / path).read_bytes()
        if b"\0" in data:
            skipped += 1
            continue
        checked += 1
        rules = dict(policy, blocked_terms=[]) if path == SETTINGS_FILE else policy
        for line_num, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
            for rule in categories(line, rules):
                findings.append({"path": label, "line": line_num, "rule": rule})
    return {"checked": checked, "skipped": skipped, "findings": findings}
