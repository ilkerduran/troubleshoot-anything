"""Incident context and project totals from local records."""

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import re

from .common import local_file
from .incidents import ACTIVE, ERROR_ID, STATES, capture, iso, rows, section
from .validation import check_reviews


def read(root, path):
    return (root / path).read_text(encoding="utf-8") if local_file(root, path) else ""


def questions(root, folder):
    text = read(root, folder / "Open_Questions.md")
    blocks = re.split(r"(?m)^### ", section(text, "To ask"))[1:]
    for block in blocks:
        if not re.search(r"(?im)^- Status:\s*answered\b", block):
            title = block.splitlines()[0]
            question = capture(r"^>\s*(.*)$", block, "")
            yield f"{title} {question}".strip()[:300]


def pending_queries(root, folder):
    logs = root / folder / "logs"
    exports = set()
    if not logs.is_symlink() and logs.is_dir():
        exports = {p.stem for p in logs.iterdir() if not p.is_symlink() and p.is_file()}
    for branch in ("monitoring", "sql"):
        directory = root / folder / "queries" / branch
        if directory.is_symlink() or directory.parent.is_symlink():
            continue
        for path in sorted(directory.glob("[0-9]*_*")):
            if path.suffix == ".md" or path.is_symlink() or not path.is_file():
                continue
            if re.search(r"Status\s*:\s*verified\b", path.read_text(encoding="utf-8"), re.I):
                continue
            yield {"query": path.name, "state": "review" if path.stem in exports else "missing"}


def errors(root):
    for row in rows(read(root, Path("docs/errors.md"))):
        match = ERROR_ID.search(row[0])
        if match and len(row) >= 6:
            yield {"id": match[0], "title": row[1], "status": row[2],
                   "key": row[4].strip(chr(96)),
                   "count": int(row[6]) if len(row) > 6 and row[6].isdigit() else 1}


def context(root, cases, key, limit):
    hits = [c for c in cases if key in (c.fields["id"], c.path.parent.name)]
    if not hits:
        hits = [c for c in cases if c.path.parent.name[11:] == key]
    if len(hits) != 1:
        raise ValueError("incident absent or ambiguous, use its exact ID or dated folder name")
    case = hits[0]
    folder = case.path.parent
    body = read(root, case.path)
    state = section(body, "Current state and next step")
    hypotheses = [row for row in rows(section(body, "Hypotheses and checks"))
                  if row[-1].lower() == "open"]
    related = [e for e in errors(root) if e["id"] in case.errors or
               (case.fields["pattern_key"] != "Unknown" and e["key"] == case.fields["pattern_key"])]
    result = {"id": case.fields["id"], "path": case.path.as_posix(),
              "status": case.fields["status"], "level": case.fields.get("level", "standard"),
              "state": capture(r"^- State:\s*(.+)", state, state or "Unknown")[:600],
              "next_step": capture(r"^- Next step:\s*(.+)", state)[:400]}
    groups = {"open_hypotheses": [" | ".join(row)[:300] for row in hypotheses],
              "questions": list(questions(root, folder)),
              "queries": list(pending_queries(root, folder)), "related_errors": related}
    for name, items in groups.items():
        result[name] = items[:limit]
    result["truncated"] = [name for name, items in groups.items() if len(items) > limit]
    return result


def status(root, cases, config, docs):
    today = datetime.now(timezone.utc).date()
    active = [c for c in cases if c.fields["status"] in ACTIVE]
    counts = Counter(c.fields["status"] for c in cases)
    queries = Counter(q["state"] for c in active for q in pending_queries(root, c.path.parent))
    opened = rows(section(docs.get(Path("docs/wiki/pending-work.md"), ""), "Open"))
    header = next(opened, [])
    items = list(opened)
    overdue = 0
    if "Due" in header:
        for row in items:
            if len(row) <= header.index("Due"):
                raise ValueError("missing Due cell in pending work")
            due = row[header.index("Due")]
            if due not in {"", "Unknown", "-"} and iso(due) < today:
                overdue += 1
    records = list(errors(root))
    issues, reminders = [], []
    check_reviews(docs, today, issues, reminders)
    if issues:
        raise ValueError("invalid review dates, run check for details")
    return {"active": len(active), "by_status": {s: counts[s] for s in sorted(STATES)},
            "pending_questions": sum(len(list(questions(root, c.path.parent))) for c in active),
            "missing_results": queries["missing"], "results_to_review": queries["review"],
            "pending_items": len(items), "overdue_followups": overdue,
            "recorded_errors": len(records), "recurring_errors": sum(e["count"] > 1 for e in records),
            "stale_references": len(reminders),
            "stale_cases": sum((today - iso(c.fields.get("updated", c.fields["opened"]))).days
                               >= config["automation"]["stale_days"] for c in active),
            "monitoring_tools": config["monitoring_tools"],
            "database_engines": config["database_engines"]}
