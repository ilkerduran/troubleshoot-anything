"""Consistency checks shared by the default and incremental modes."""

from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote
import hashlib
import os
import re

from .catalog import labels
from .common import QUERY_EXTENSIONS, changes, linked, local_file, private, repository, walk
from .config import SETTINGS_FILE, load
from .incidents import ACTIVE, ERROR_ID, STATES, capture, collect, iso, rows, section
from .security import scan


def check_reviews(docs, today, issues, warnings):
    for path, text in docs.items():
        if path.parts[:2] != ("docs", "reference") and path.name != "known-issues.md":
            continue
        for table in text.split("\n\n"):
            records = rows(table)
            columns = next(records, [])
            if "Review after" not in columns:
                continue
            for row in records:
                if not row[0].startswith(("<", "`<")):
                    check_review(path, columns, row, today, issues, warnings)


def check_review(path, columns, row, today, issues, warnings):
    try:
        verified = row[columns.index("Last verified")]
        review = row[columns.index("Review after")]
        last = None if verified == "Unknown" else iso(verified)
        if review == "Unknown":
            return
        due = iso(review)
        if last and last > due:
            raise ValueError
        if due <= today:
            warnings.append(f"{path}: review due for {row[0]}")
    except (ValueError, IndexError):
        issues.append(f"{path}: invalid review dates for {row[0]}")


def registry(docs, path, pattern, issues):
    seen = set()
    for row in rows(docs.get(Path(path), "")):
        match = re.search(pattern, row[0])
        if match:
            if match[0] in seen:
                issues.append(f"{path}: duplicate ID {match[0]}")
            seen.add(match[0])
    return seen


def check_documents(docs, case, issues):
    folder = case.path.parent
    status = case.fields["status"]
    level = case.fields.get("level", "standard")
    readme = docs[case.path]
    problem = docs.get(folder / "Problem.md")
    if problem is None:
        if level == "major":
            issues.append(f"{folder}: major case requires Problem.md")
    elif capture(r"\| Status: (\w+)", problem) != status:
        issues.append(f"{folder}: inconsistent summary status")

    if level == "major":
        for heading in ("Timeline (UTC)", "Hypotheses and checks"):
            table = list(rows(section(readme, heading)))
            if not any(len(row) >= 2 and row[1] and not row[1].startswith("<")
                       for row in table[1:]):
                issues.append(f"{folder}: major case needs a row in {heading}")

    if status == "resolved":
        owner = "README.md" if level == "quick" else "Solution.md"
        record = docs.get(folder / owner, "")
        evidence = section(record, "Verification")
        if not evidence or re.search(r"Verification:\s*partial", record, re.I):
            issues.append(f"{folder}: missing resolution evidence in {owner}")
    elif status == "closed" and "level" in case.fields:
        if not section(readme, "Closure"):
            issues.append(f"{folder}: missing closure reason and verification gaps")


def check_cases(root, docs, cases, issues, warnings, affected=None):
    errors = registry(docs, "docs/errors.md", ERROR_ID, issues)
    registry(docs, "docs/wiki/decisions.md", r"\bDEC-\d{8}-\d{2}\b", issues)
    registry(docs, "docs/wiki/sources.md", r"\bSRC-\d{3}\b", issues)
    pending = docs.get(Path("docs/wiki/pending-work.md"), "").partition("## Done")[0]
    manual = {}
    for page, text in docs.items():
        if not re.fullmatch(r"incidents/(?:\d{4}/)?README\.md", page.as_posix()):
            continue
        for row in rows(text):
            if len(row) == 6 and row[3] in STATES:
                slug = capture(r"\b(\d{4}-\d{2}-\d{2}-[a-z0-9-]+)", row[0], "")
                if slug in manual:
                    issues.append(f"{page}: duplicate case row {slug}")
                if slug:
                    manual[slug] = row[3]

    for case in cases:
        folder = case.path.parent
        if affected is not None and folder not in affected:
            manual.pop(folder.name, None)
            continue
        status = case.fields["status"]
        if manual.pop(folder.name, status) != status:
            issues.append(f"{folder}: stale manual index status")
        if status == "blocked" and folder.name not in pending:
            issues.append(f"{folder}: blocked case missing from open pending work")
        check_documents(docs, case, issues)
        for error in case.errors:
            if error not in errors:
                issues.append(f"{folder}: unknown error ID {error}")
        numbers = set()
        logs = root / folder / "logs"
        # Match local filenames only. A matching export never proves verification.
        exports = set()
        if logs.is_dir() and not logs.is_symlink():
            exports = {p.stem for p in logs.iterdir() if not p.is_symlink() and p.is_file()}
        for branch in ("monitoring", "sql"):
            directory = root / folder / "queries" / branch
            if directory.is_symlink() or directory.parent.is_symlink():
                issues.append(f"{folder}: linked query directory")
                continue
            for query in directory.glob("*"):
                if query.name.startswith(".") or query.suffix == ".md":
                    continue
                number = capture(r"^(\d{2,})_.+\..+$", query.name, "")
                if not number or int(number) < 1:
                    issues.append(f"{folder}: invalid query filename {query.name}")
                elif int(number) in numbers:
                    issues.append(f"{folder}: duplicate query number {number}")
                else:
                    numbers.add(int(number))
                if query.stem in exports and query.is_file() and not query.is_symlink():
                    header = query.read_text(encoding="utf-8")
                    if re.search(r"Status\s*:\s*untested\b", header, re.I):
                        warnings.append(f"{folder}: result available for untested query {number}")
    for slug in manual:
        issues.append(f"manual index refers to missing case {slug}")


REGISTERS = {Path("docs") / name for name in
             ("errors.md", "wiki/decisions.md", "wiki/sources.md", "wiki/pending-work.md")}


def documents(root, selected=None):
    if selected is None:
        files = set(walk(root, ["docs", "incidents", "queries", "scripts"]))
        files.update(p.relative_to(root) for p in root.glob("*.md"))
        files.add(Path("inbox/README.md"))
    else:
        files = selected
    return {p: (root / p).read_text(encoding="utf-8") for p in sorted(files)
            if p.suffix.lower() == ".md" and not private(p) and local_file(root, p)}


HEADING = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t#]*$")
ANCHOR_TAG = re.compile(r"<a\s+(?:id|name)=\"([^\"]+)\"", re.I)
# A routing reference in AGENTS.md: "file.md#anchor", or "#anchor" for the file named before it.
ROUTE = re.compile(r"(?:([\w./-]+\.md))?#([a-z0-9][a-z0-9-]*)")
ROUTE_FOLDERS = (Path("."), Path("docs/wiki/method"))


FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def unfenced(text):
    """Lines outside code fences. A fence closes only with the same character, at least as
    long and with nothing after it, so a ``` line inside a ```` block stays inside."""
    fence = None
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence:
            marker = match.group(1) if match else ""
            if (marker[:1] == fence[:1] and len(marker) >= len(fence)
                    and not match.group(2).strip()):
                fence = None
            continue
        if match:
            fence = match.group(1)
            continue
        yield line


def slug(text):
    """GitHub-style heading anchor: link text kept, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def anchors(text):
    """Anchors a Markdown page offers: headings (duplicates get -1, -2 ...) and <a id> tags."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    found, counts = set(), {}
    for line in unfenced(text):
        found.update(a.lower() for a in ANCHOR_TAG.findall(line))
        match = HEADING.match(line)
        if match:
            base = slug(match.group(1))
            count = counts.get(base, 0)
            counts[base] = count + 1
            found.add(base if count == 0 else f"{base}-{count}")
    return found


def check_links(root, docs, issues, warnings, full, selected):
    links = {}
    indexed = set()
    known = {}

    def has_anchor(page, fragment):
        if page.suffix.lower() != ".md":
            return True
        if page not in known:
            text = docs.get(page)
            if text is None:
                text = (root / page).read_text(encoding="utf-8") if local_file(root, page) else ""
            known[page] = anchors(text)
        return unquote(fragment).lower() in known[page]

    for path, text in docs.items():
        if selected is not None and path not in selected and path.parts[0] != "queries":
            continue
        links[path] = set()
        for line in unfenced(text):
            for dest, fragment in re.findall(r"\]\(([^)#\s]*)(?:#([^)\s]*))?\)", line):
                if not dest:
                    if fragment and not has_anchor(path, fragment):
                        issues.append(f"{path}: broken anchor #{fragment}")
                    continue
                if "://" in dest or dest.startswith("mailto:"):
                    continue
                target = (root / path.parent / unquote(dest)).resolve()
                if not target.is_relative_to(root) or not target.exists():
                    issues.append(f"{path}: broken local link to {dest}")
                    continue
                rel = target.relative_to(root)
                if fragment and target.is_file() and not has_anchor(rel, fragment):
                    issues.append(f"{path}: broken anchor {dest}#{fragment}")
                if private(rel):
                    issues.append(f"{path}: link to local-only evidence")
                elif target.is_dir():
                    links[path].add(rel / "README.md")
                else:
                    links[path].add(rel)
                if path.parts[0] == "queries" and path.name == "README.md":
                    indexed.add(rel)

    # AGENTS.md routes tasks to page sections in plain text; check them on every run,
    # because a renamed heading breaks the route without touching AGENTS.md.
    agents = docs.get(Path("AGENTS.md"))
    if agents is None and local_file(root, Path("AGENTS.md")):
        agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    for line in (agents or "").splitlines():
        if not line.startswith("|"):
            continue
        last = None
        for name, fragment in ROUTE.findall(line):
            last = name or last
            page = next((folder / last for folder in ROUTE_FOLDERS
                         if last and local_file(root, folder / last)), None)
            if page is not None and not has_anchor(page, fragment):
                issues.append(f"AGENTS.md: broken route {last}#{fragment}")

    if selected is not None and not any(p.parts[0] == "queries" for p in selected):
        return
    fingerprints = {}
    for query in walk(root, ["queries"]):
        if query.suffix.lower() not in QUERY_EXTENSIONS:
            continue
        if query not in indexed:
            issues.append(f"{query}: missing query index link")
        if full:
            digest = hashlib.sha256((root / query).read_bytes()).digest()
            if digest in fingerprints:
                warnings.append(f"{query}: duplicate query file of {fingerprints[digest]}")
            fingerprints[digest] = query
    if full:
        seen = set()
        todo = [Path("docs/index.md")]
        while todo:
            page = todo.pop()
            if page not in seen:
                seen.add(page)
                todo.extend(links.get(page, ()))
        for path in docs.keys() - seen:
            if path.parts[0] == "docs":
                warnings.append(f"{path}: unreachable from docs/index.md")


def validate(root, config, mode):
    issues, warnings = [], []
    today = datetime.now(timezone.utc).date()
    cases = collect(root, issues)
    selected = None
    if mode == "changed" or (mode == "quick" and repository(root)):
        selected = changes(root)
    affected = None
    link_scope = selected
    if selected is not None and any(not (root / p).exists() for p in selected):
        # A deletion or rename can break an incoming link in any unchanged file.
        link_scope = None
    if mode == "changed" and link_scope is not None and not (
            selected & REGISTERS or SETTINGS_FILE in selected or
            any(p.parts[0] == "incidents" and len(p.parts) < 4 for p in selected)):
        affected = {Path(*p.parts[:3]) for p in selected
                    if p.parts[0] == "incidents" and len(p.parts) >= 4}
        needed = selected | REGISTERS | {Path("incidents/README.md")}
        for folder in affected:
            needed.update(folder / name for name in ("README.md", "Problem.md", "Solution.md"))
            needed.add(folder.parent / "README.md")
        if any(p.parts[0] == "queries" for p in selected):
            needed.update(p for p in walk(root, ["queries"]) if p.name == "README.md")
        docs = documents(root, needed)
    else:
        docs = documents(root)
    if Path("docs/errors.md") not in docs:
        issues.append("missing error register")
    for folder in ("docs", "incidents", "queries", "scripts"):
        if (root / folder).exists() and linked(root / folder):
            warnings.append(f"{folder}: reached through a link or junction, skipped by checks and search")
    check_links(root, docs, issues, warnings, mode == "full", link_scope)
    check_cases(root, docs, cases, issues, warnings, affected)
    if mode != "quick":
        if (root / SETTINGS_FILE).exists() and any(
                config[k] != v for k, v in labels(root, config).items()):
            warnings.append(f"{SETTINGS_FILE}: catalog labels changed, run kit.py config")
        check_reviews(docs, today, issues, warnings)
    if mode == "full":
        for case in cases:
            f = case.fields
            age = (today - iso(f.get("updated", f["opened"]))).days
            if f["status"] in ACTIVE and age >= config["automation"]["stale_days"]:
                warnings.append(f"{case.path}: active without update for {age} days")

    audit = scan(root, config["data_policy"], selected if mode == "changed" else None)
    if selected is not None and mode == "changed":
        staged = scan(root, load(root, staged=True)["data_policy"], staged=True)
        for hit in staged["findings"]:
            if hit not in audit["findings"]:
                audit["findings"].append(hit)
    issues.extend(f"{hit['path']}:{hit['line']}: {hit['rule']}" for hit in audit["findings"])
    if os.sep != "/":
        # Messages embed Path objects; report repository paths with "/" on every OS.
        issues = [m.replace(os.sep, "/") for m in issues]
        warnings = [m.replace(os.sep, "/") for m in warnings]
    return {"mode": mode, "cases": len(cases), "issues": sorted(issues),
            "warnings": sorted(warnings), "skipped": audit["skipped"]}
