"""Run python3 -B scripts/tools/test_kit.py. All examples live in temporary folders."""

from contextlib import redirect_stdout, redirect_stderr
from io import BytesIO, StringIO, TextIOWrapper
import json
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import kit


TEMPLATE = Path(__file__).resolve().parents[2] / "incidents/_template"


def link_folder(link, target):
    """Link a folder: a symlink, or a junction where Windows refuses symlinks without the privilege."""
    target.mkdir(parents=True, exist_ok=True)
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError:
        import _winapi  # Windows only; junctions need no privilege
        _winapi.CreateJunction(str(target), str(link))


class KitTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write("docs/errors.md", "| ERR-20260101-001 | example |\n")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def case(self, slug="alpha", status="open", day="2026-01-01", legacy=False, level="quick"):
        folder = Path("incidents") / day[:4] / f"{day}-{slug}"
        if legacy:
            text = (f"# Case\n- Opened: {day} | Status: {status}\n- Severity: 3 | Owner: team\n"
                    "- Environment / instance: test, region\n- Area / pattern key: app, `app/lag`\n")
        else:
            text = (TEMPLATE / "README.md").read_text(encoding="utf-8")
            text = text.replace("YYYY-MM-DD", day).replace("YYYYMMDD", day.replace("-", ""))
            text = text.replace("short-slug", slug).replace("status: open", f"status: {status}")
            if level is None:
                text = text.replace("level: quick\n", "")
            else:
                text = text.replace("level: quick", f"level: {level}")
        self.write(folder / "README.md", text)
        return folder

    def command(self, *args, expected=0):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = kit.main(self.root, list(args))
        self.assertEqual(expected, code, err.getvalue())
        return out.getvalue(), err.getvalue()

    def test_solo_mixed_versions_and_years(self):
        self.case()
        self.case("legacy", "mitigated", legacy=True)
        self.case("old", "closed", "2025-12-31", level=None)
        self.command("check")
        active, _ = self.command("index")
        self.assertIn("INC-20260101-alpha", active)
        self.assertIn("app/lag", active)
        self.assertNotIn("old", active)
        old, _ = self.command("index", "--year", "2025")
        self.assertIn("old", old)
        self.assertNotIn("alpha", old)

    def test_integration_is_order_independent_and_read_only(self):
        self.case("beta")
        self.case("alpha")
        before = {p: p.read_bytes() for p in self.root.rglob("*.md")}
        first, _ = self.command("index")
        self.command("check")
        self.assertEqual(first, self.command("index")[0])
        self.assertEqual(2, first.count("INC-"))
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*.md")})

    def test_fail_closed_on_duplicate_or_invalid_header(self):
        self.case()
        path = self.root / self.case("beta") / "README.md"
        text = path.read_text(encoding="utf-8")
        for change, message in [
            (text.replace("beta", "alpha"), "duplicate incident ID"),
            (text.replace("status: open", "status: bad"), "invalid status"),
            (text.replace("updated: 2026", "updated: 2025"), "precedes opened"),
            (text.replace("severity: Unknown", "severity: 9"), "invalid severity"),
            (text.replace("level: quick", "level: urgent"), "invalid level"),
            (text.replace("status: open", "status: open\nstatus: closed"), "repeated"),
        ]:
            path.write_text(change, encoding="utf-8")
            out, err = self.command("index", expected=1)
            self.assertEqual("", out)
            self.assertIn(message, err)

    def test_concurrent_id_and_number_collisions(self):
        folder = self.case()
        for branch in ["monitoring/01_time.spl", "sql/01_check.sql"]:
            self.write(folder / "queries" / branch, "untested")
        self.write("docs/errors.md", "| ERR-20260101-001 |\n" * 2)
        self.write("docs/wiki/sources.md", "| SRC-001 |\n" * 2)
        self.write("docs/wiki/decisions.md", "| DEC-20260101-01 |\n" * 2)
        _, err = self.command("check", expected=1)
        self.assertEqual(3, err.count("duplicate ID"))
        self.assertIn("duplicate query number", err)

    def test_blocked_and_stale_summaries(self):
        folder = self.case(status="blocked")
        self.write(folder / "Problem.md", "- Opened: 2026-01-01 | Status: open")
        self.write("incidents/README.md", f"| {folder.name} | day | 1 | open | key | id |")
        _, err = self.command("check", expected=1)
        for msg in ("pending work", "summary status", "stale manual"):
            self.assertIn(msg, err)

    def test_evidence_and_links(self):
        folder = self.case(status="resolved", level="standard")
        self.write(folder / "Solution.md", (TEMPLATE / "Solution.md").read_text(encoding="utf-8"))
        self.write(folder / "Open_Questions.md", "[missing](missing.md)")
        _, err = self.command("check", expected=1)
        self.assertIn("missing resolution evidence", err)
        self.assertIn("broken local link", err)
        self.write(folder / "Solution.md", "# Fix\n## Verification\n2026-01-01 query 01 passed.")
        self.write(folder / "Open_Questions.md", "[case](README.md)")
        self.command("check")

    def test_quick_readme_only(self):
        folder = self.case(status="resolved")
        path = self.root / folder / "README.md"
        original = path.read_text(encoding="utf-8")
        for value in ("", "<check and result>", "<!-- comment -->", "TODO"):
            path.write_text(original + "\n## Verification\n" + value, encoding="utf-8")
            self.assertIn("evidence in README.md", self.command("check", expected=1)[1])
        path.write_text(original + "\n## Verification\n2026-01-01 retry completed, no backlog.", encoding="utf-8")
        self.command("check")
        self.assertEqual([path], list(path.parent.iterdir()))
        self.assertIn("| quick | resolved |", self.command("index", "--year", "2026")[0])

    def test_closed_needs_reason_but_no_solution(self):
        folder = self.case(status="closed")
        self.assertIn("closure reason", self.command("check", expected=1)[1])
        with (self.root / folder / "README.md").open("a", encoding="utf-8") as out:
            out.write("\n## Closure\nDuplicate report. Cause and fix unverified.\n")
        self.command("check")

    def test_promote_to_major_in_place(self):
        folder = self.case()
        path = self.root / folder / "README.md"
        text = path.read_text(encoding="utf-8").replace("level: quick", "level: major")
        path.write_text(text, encoding="utf-8")
        errors = self.command("check", expected=1)[1]
        for missing in ("Problem.md", "Timeline (UTC)", "Hypotheses and checks"):
            self.assertIn(missing, errors)
        self.write(folder / "Problem.md", "- Opened: 2026-01-01 | Status: open")
        path.write_text(text + """
## Timeline (UTC)
| Time | Event | Role | Approval | Source |
| --- | --- | --- | --- | --- |
| 11:00 | Alert | operations | n/a | monitor |

## Hypotheses and checks
| # | Hypothesis | Check | Result | Status |
| --- | --- | --- | --- | --- |
| H1 | Backlog | 01 | pending | open |
""", encoding="utf-8")
        self.command("check")
        path.write_text(path.read_text(encoding="utf-8").replace("status: open", "status: resolved"))
        self.write(folder / "Problem.md", "- Opened: 2026-01-01 | Status: resolved")
        self.assertIn("evidence in Solution.md", self.command("check", expected=1)[1])
        self.write(folder / "Solution.md", "# Fix\n## Verification\n2026-01-01 backlog cleared.")
        self.command("check")

    def test_older_resolutions_still_require_solution(self):
        for legacy, slug in ((False, "v12"), (True, "v11")):
            folder = self.case(slug, "resolved", legacy=legacy, level=None)
            self.assertIn("evidence in Solution.md", self.command("check", expected=1)[1])
            self.write(folder / "Solution.md", "# Fix\n## Verification\n2026-01-01 check passed.")
            self.command("check")

    def test_manual_review_reminder_and_private_folders(self):
        folder = self.case()
        for name in (folder / "logs/x.md", folder / "outbox/draft.md", "inbox/raw.md"):
            self.write(name, "[private](missing.md)")
        path = self.write("docs/reference/test.md", "| App | Last verified | Review after |\n"
                          "| --- | --- | --- |\n| app | 2000-01-01 | 2000-02-01 |")
        self.assertIn("review due", self.command("check")[1])
        path.write_text(path.read_text(encoding="utf-8").replace("2000-02", "1999-02"))
        self.assertIn("invalid review dates", self.command("check", expected=1)[1])

    def test_query_library_coverage(self):
        self.write("queries/sql/sample/query.sql", "-- example")
        self.assertIn("missing query index link", self.command("check", expected=1)[1])
        self.write("queries/sql/README.md", "[Example](sample/query.sql)")
        self.command("check")

    def test_local_export_does_not_verify_a_query(self):
        folder = self.case()
        query = self.write(folder / "queries/sql/01_status.sql", "-- Status : untested")
        self.write(folder / "logs/01_status.csv", "").write_bytes(b"\xff")
        self.assertIn("untested query 01", self.command("check")[1])
        self.assertIn("untested", query.read_text(encoding="utf-8"))


    def as_json(self, *args, expected=0):
        out, err = self.command(*args, "--json", expected=expected)
        self.assertEqual(err, "")
        return json.loads(out)

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Kit", "-c", "user.email=kit",
             "-c", "commit.gpgsign=false", "-c", "core.hooksPath=" + str(self.root / ".hooks"),
             *args], cwd=self.root, stderr=subprocess.STDOUT)

    def baseline(self):
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "temporary baseline")

    def test_search_is_literal_scoped_and_bounded(self):
        folder = self.case()
        self.write(folder / "Solution.md", "# Queue\nResult [A] timeout")
        self.write("docs/solutions/example.md", "Queue [A] timeout")
        self.write("queries/sql/db/example.sql", "-- Queue [A] timeOUT")
        self.write("docs/reference/test.md", "timeout [A] queue")
        for place in (folder / "logs", folder / "outbox", Path("inbox"), Path("incidents/_template")):
            self.write(place / "private.md", "Queue [A] timeout")
        result = self.as_json("search", "QUEUE", "[a]", "timeout", "--limit", "2")
        self.assertEqual(result["total"], 4)
        self.assertEqual(len(result["matches"]), 2)
        self.write("scripts/tools/kit.json", json.dumps({"search_folders": ["docs"], "automation": {"search_limit": 1}}))
        result = self.as_json("search", "queue [a] timeout")
        self.assertEqual(result["total"], 2)
        self.assertEqual(len(result["matches"]), 1)
        self.assertEqual(self.as_json("search", "no match")["total"], 0)

    def test_case_context_and_totals(self):
        folder = self.case()
        path = self.root / folder / "README.md"
        text = path.read_text(encoding="utf-8").replace("<applicable error IDs, sources and earlier cases>", "ERR-20260101-001")
        text = text.replace("<one action and role, or done>", "Check queue")
        path.write_text(text + """
## Hypotheses and checks
| # | Hypothesis | Check | Result | Status |
| --- | --- | --- | --- | --- |
| H1 | Backlog | 01 | pending | open |
| H2 | Latency | 02 | normal | rejected |
""", encoding="utf-8")
        self.write("docs/errors.md", "| ERR-20260101-001 | Backlog | open | db | db/lag | 2026-01-01 | 2 |")
        self.write(folder / "Open_Questions.md", """# Questions
## To ask
### Q1. To: ops
> When did the queue grow?
- Status: sent 2026-01-02
## Answered
### Q2. To: ops
> Old question
""")
        self.write(folder / "queries/sql/01_check.sql", "-- Status: untested")
        self.write(folder / "queries/sql/02_old.sql", "-- Status: verified")
        self.write(folder / "queries/monitoring/03_lag.spl", "Status: untested")
        self.write(folder / "logs/01_check.csv", "private result")
        self.write("docs/wiki/pending-work.md", "# Items\n## Open\n| Item | Due |\n| --- | --- |\n"
                   "| Check process | 2000-01-01 |\n## Done\n| Ignore | 2001-01-01 |")
        self.write("docs/reference/test.md", "| App | Last verified | Review after |\n"
                   "| --- | --- | --- |\n| app | 2000-01-01 | 2000-01-02 |")
        context = self.as_json("context", "INC-20260101-alpha")
        self.assertEqual(context, self.as_json("context", "alpha"))
        self.assertEqual(context["next_step"], "Check queue")
        self.assertEqual(len(context["questions"]), 1)
        self.assertEqual(len(context["open_hypotheses"]), 1)
        self.assertEqual(context["related_errors"][0]["count"], 2)
        self.assertNotIn("private result", str(context))
        self.assertEqual({q["state"] for q in context["queries"]}, {"review", "missing"})
        status = self.as_json("status")
        for key in ("active", "pending_questions", "results_to_review", "missing_results",
                    "overdue_followups", "recorded_errors", "recurring_errors", "stale_references"):
            self.assertEqual(status[key], 1, key)
        self.case("alpha", day="2026-01-02")
        self.assertIn("ambiguous", self.as_json("context", "alpha", expected=2)["error"])

    def test_catalog_sync_is_scoped_and_repeatable(self):
        path = self.write("scripts/tools/kit.json", '{"automation":{"search_limit":3}}')
        self.write("docs/wiki/overview.md", """## Tools
| Purpose | Tool | Notes |
| --- | --- | --- |
| Monitoring / logs | Monitor A, Monitor B | internal |
| Databases | <example> | example |
| Tickets / chat | Skip | skip |
""")
        self.write("docs/wiki/monitoring.md", """| Dashboard | Tool |
| --- | --- |
| Chart | monitor a |
| Another | Unknown |
| Example | <tool> |
""")
        self.write("docs/reference/databases.md", """| Database | Engine | Server |
| --- | --- | --- |
| db-name | Engine X | private-host |
| example | <SQL Server> | example |
""")
        before = path.read_bytes()
        preview = self.as_json("config")
        self.assertTrue(preview["needs_update"])
        self.assertEqual(preview["monitoring_tools"], ["Monitor A", "Monitor B"])
        self.assertEqual(preview["database_engines"], ["Engine X"])
        self.assertEqual(self.as_json("status")["database_engines"], ["Engine X"])
        self.assertIn("catalog labels changed", str(self.as_json("check")["warnings"]))
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(self.as_json("config", "--apply")["written"])
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["automation"]["search_limit"], 3)
        self.assertEqual(data["database_engines"], ["Engine X"])
        self.assertNotIn("private-host", str(data))
        self.assertNotIn("db-name", str(data))
        self.assertFalse(self.as_json("config", "--apply")["written"])
        self.assertNotIn("catalog labels changed", str(self.as_json("check")["warnings"]))

    def test_catalog_ignores_sensitive_cells_and_creates_settings(self):
        self.write("scripts/tools/kit.py", "")
        self.write("docs/reference/databases.md", "| Database | Engine |\n| db | "
                   + "tester" + "@" + "example.invalid |\n")
        result = self.as_json("config", "--apply")
        self.assertTrue(result["written"])
        self.assertEqual(result["database_engines"], [])
        self.assertEqual(kit.config.load(self.root), kit.config.DEFAULTS)

    def workspace(self, private="Unknown", system="<system>", mode="Team"):
        for name in kit.setup.CORE:
            if not (self.root / name).exists():
                self.write(name, "# Starter\n")
        self.write("docs/wiki/overview.md", f"## System\n{system}\n")
        self.write("docs/wiki/decisions.md", "| Setup choice | Value |\n| --- | --- |\n"
                   f"| Usage mode | {mode} |\n| Private workspace | {private} |\n")

    def snapshot(self):
        return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

    def test_setup_preview_and_repeat_preserve_local_content(self):
        self.workspace()
        self.write("scripts/collect.sh", "keep")
        self.write("docs/reference/databases.md", "| Database | Engine |\n| db-a | Engine X |\n")
        before = self.snapshot()
        preview = self.as_json("init")
        self.assertIn("queries/monitoring", preview["create"])
        self.assertIn("scripts/tools/kit.json", preview["create"])
        self.assertFalse(preview["applied"])
        self.assertEqual(before, self.snapshot())
        self.assertTrue(self.as_json("init", "--apply")["applied"])
        after = self.snapshot()
        self.assertTrue(before.items() <= after.items())
        self.assertEqual(kit.config.load(self.root)["database_engines"], ["Engine X"])
        self.assertFalse(self.as_json("init", "--apply")["applied"])
        self.assertEqual(after, self.snapshot())

    def test_setup_restores_only_missing_approved_starters(self):
        self.write("AGENTS.md", "local rules")
        self.write("clean/README.md", "Kit version: 1.4 (older)")
        self.write("clean/AGENTS.md", "other rules")
        self.write("clean/docs/wiki/overview.md", "starter")
        self.write("clean/docs/reference/private.md", "ignore")
        args = ["init", "--templates", str(self.root / "clean")]
        before = self.snapshot()
        self.as_json(*args, "--apply", expected=2)
        self.assertEqual(before, self.snapshot())
        self.write("clean/README.md", f"Kit version: {kit.setup.VERSION} (current)")
        self.assertIn("docs/wiki/overview.md", self.as_json(*args)["create"])
        self.assertFalse((self.root / "docs/wiki/overview.md").exists())
        self.as_json(*args, "--apply")
        self.assertEqual((self.root / "AGENTS.md").read_text(encoding="utf-8"), "local rules")
        self.assertEqual((self.root / "docs/wiki/overview.md").read_text(encoding="utf-8"), "starter")
        self.assertFalse((self.root / "docs/reference/private.md").exists())

    def test_setup_refuses_conflicts_and_symlinks_before_writing(self):
        self.write("queries", "file")
        (self.root / "docs").mkdir(exist_ok=True)
        link_folder(self.root / "docs/wiki", self.root / "outside")
        result = self.as_json("init", "--apply", expected=1)
        self.assertFalse(result["applied"])
        self.assertIn("docs/wiki", str(result["issues"]))
        self.assertIn("queries", str(result["issues"]))
        self.assertFalse((self.root / "scripts").exists())
        self.assertEqual(list((self.root / "outside").iterdir()), [])

    def test_doctor_fresh_partial_ready_and_resume(self):
        self.workspace()
        self.write("queries/monitoring/splunk/README.md", "example")
        self.write("queries/sql/_example/sample.sql", "example")
        self.write("docs/reference/applications.md", "| Application |\n| <app> |\n")
        self.write("docs/wiki/monitoring.md", "```md\n| Tool |\n| Example |\n```\n")
        before = self.snapshot()
        result = self.as_json("doctor")
        self.assertEqual(result["workspace"], "NOT INITIALIZED")
        self.assertEqual(result["usage_mode"], "Team")
        self.assertFalse(any(result["counts"].values()))
        self.assertEqual(before, self.snapshot())
        self.workspace(system="Example")
        self.assertEqual(self.as_json("doctor")["workspace"], "PARTIAL")
        self.workspace("Confirmed", "Example", "Solo")
        with (self.root / "docs/wiki/decisions.md").open("a", encoding="utf-8") as out:
            out.write("| SQL | Deferred |\n| Sources | Not applicable |\n")
        ready = self.as_json("doctor")
        self.assertEqual(ready["workspace"], "READY")
        self.assertEqual(ready["usage_mode"], "Solo")
        self.assertEqual(ready["capabilities"]["SQL"], "DEFERRED")
        self.assertEqual(ready["capabilities"]["Sources"], "NOT APPLICABLE")
        self.assertEqual(ready, self.as_json("doctor"))

    def test_doctor_keeps_diagnosing_invalid_settings(self):
        self.workspace("Confirmed", "Example")
        self.write("scripts/tools/kit.json", '{"schema_version":99}')
        self.write("docs/reference/applications.md", "| Application |\n| app-a |\n")
        before = self.snapshot()
        result = self.as_json("doctor", expected=1)
        self.assertTrue(result["system_recorded"])
        self.assertEqual(result["counts"]["applications"], 1)
        self.assertEqual(result["workspace"], "BLOCKED")
        self.assertIn("kit.json", str(result["issues"]))
        self.as_json("init", "--apply", expected=2)
        self.assertEqual(before, self.snapshot())

    def test_resume_legacy_adoption_without_replacing_custom_pages(self):
        self.workspace()
        self.write("CHANGELOG.md", "Started from kit version 1.4 on 2026-01-01\n")
        overview = self.write("docs/wiki/overview.md", "# See the internal project manual\n")
        self.assertEqual(self.as_json("doctor")["workspace"], "PARTIAL")
        self.as_json("init", "--apply")
        self.assertEqual(overview.read_text(encoding="utf-8"), "# See the internal project manual\n")

    def test_setup_preview_redacts_labels_and_skips_private_material(self):
        self.workspace()
        self.write("docs/wiki/monitoring.md", "| Tool |\n| Monitor |\n| Hidden |\n")
        self.write("scripts/tools/kit.json", '{"data_policy":{"blocked_terms":["Hidden"]}}')
        self.write("inbox/raw.md", "").write_bytes(b"\xff")
        self.write("scripts/logs/results.md", "").write_bytes(b"\xff")
        self.assertEqual(self.as_json("init")["add_labels"], ["Monitor"])
        self.assertEqual(self.as_json("doctor")["counts"]["monitoring_tools"], 1)

    def test_doctor_incomplete_permissions_and_multiple_engines(self):
        self.workspace("Confirmed", "Example")
        self.write("docs/wiki/sources.md", "| Source | Allowed |\n| sample | Unknown |\n")
        self.write("docs/reference/databases.md",
                   "| Database | Engine |\n| db-a | Engine A |\n| db-b | Engine B |\n")
        self.write("docs/wiki/monitoring.md", "| Tool |\n| Monitor |\n")
        rules = "| Engine | Read rule |\n| Engine A | Test rule |\n"
        self.write("queries/sql/README.md", rules)
        result = self.as_json("doctor")
        self.assertEqual(result["workspace"], "READY")
        self.assertEqual(result["capabilities"]["SQL"], "NEEDS SETUP")
        self.assertIn("permissions", str(result["warnings"]))
        self.assertIn("time zones", str(result["warnings"]))
        self.write("queries/sql/README.md", rules + "| Engine B | Test rule |\n")
        self.write("docs/reference/environments.md", "| Source | Time zone |\n| Monitor | UTC |\n")
        result = self.as_json("doctor")
        self.assertEqual(result["capabilities"]["SQL"], "RECORDED")
        self.assertNotIn("time zones", str(result["warnings"]))

    def test_doctor_blocks_declined_storage_and_conflicting_setup(self):
        self.workspace("Declined", "Example")
        self.assertEqual(self.as_json("doctor", expected=1)["workspace"], "BLOCKED")
        self.workspace("Confirmed", "Example")
        with (self.root / "docs/wiki/decisions.md").open("a", encoding="utf-8") as out:
            out.write("| Usage mode | Solo |\n")
        self.assertIn("duplicate", str(self.as_json("doctor", expected=1)["issues"]))

    def test_catalog_retains_saved_labels_until_explicit_removal(self):
        path = self.write("scripts/tools/kit.json", json.dumps({
            "monitoring_tools": ["Old"], "database_engines": ["Other"],
            "automation": {"context_limit": 5}}))
        self.write("docs/reference/databases.md", "| Engine |\n| <sample> |\n| Unknown |\n")
        self.write("docs/wiki/monitoring.md", "| Tool |\n| <example> |\n")
        before = path.read_bytes()
        self.assertFalse(self.as_json("config", "--apply")["written"])
        self.assertEqual(path.read_bytes(), before)
        self.write("docs/wiki/monitoring.md", "| Tool |\n| New |\n")
        self.assertIn("scripts/tools/kit.json", self.as_json("init")["update"])
        self.as_json("init", "--apply")
        self.assertEqual(self.as_json("config")["monitoring_tools"], ["Old", "New"])
        self.as_json("config", "--remove-tool", "new", "--apply", expected=2)
        self.assertEqual(self.as_json("config", "--remove-tool", "old")["monitoring_tools"], ["New"])
        self.assertEqual(self.as_json("config")["monitoring_tools"], ["Old", "New"])
        self.as_json("config", "--remove-tool", "old", "--remove-engine", "Other", "--apply")
        settings = kit.config.load(self.root)
        self.assertEqual(settings["monitoring_tools"], ["New"])
        self.assertEqual(settings["database_engines"], [])
        self.assertEqual(settings["automation"]["context_limit"], 5)

    def test_settings_live_beside_cli(self):
        self.write("kit.json", "unrelated project file")
        self.assertEqual(self.as_json("status")["monitoring_tools"], [])
        self.write("scripts/tools/kit.json", '{"monitoring_tools":["sample"]}')
        self.assertEqual(self.as_json("status")["monitoring_tools"], ["sample"])

    def test_configuration_rejects_bad_settings(self):
        for bad in ({"schema_version": 2}, {"automation": {"search_limit": True}},
                    {"search_folders": ["../inbox"]}, {"invalid": []}):
            self.write("scripts/tools/kit.json", json.dumps(bad))
            self.assertIn("error", self.as_json("status", expected=2))
        self.write("scripts/tools/kit.json", '{"schema_version":1,"schema_version":2}')
        self.assertIn("duplicate", self.as_json("status", expected=2)["error"])

    def test_scanner_distinguishes_pattern_definition_from_values(self):
        self.write("scripts/sample.py", '"token": re.compile("sample")')
        self.command("scan")
        self.write("docs/example.md", "token" + "=syntheticvalue")
        found = self.as_json("scan", expected=1)["findings"]
        self.assertEqual(found, [{"path": "docs/example.md", "line": 1, "rule": "credential"}])

    def test_scan_redaction_and_policy(self):
        sample = "tester" + "@" + "example.invalid"
        card = "4" + "1" * 15
        examples = [sample, card, "api_key" + "=syntheticvalue", "-----BEGIN " + "PRIVATE KEY-----",
                    "https" + "://user" + ":demo" + "@localhost", "/Users" + "/example/work",
                    "+351" + " 912 345 678", "10." + "0.0.1", "blocked phrase"]
        self.write("scripts/tools/kit.json", json.dumps({"data_policy": {"blocked_terms": [examples[-1]]}}))
        self.write("docs/test.md", "\n".join(examples))
        result = self.as_json("scan", expected=1)
        self.assertEqual({h["rule"] for h in result["findings"]},
                         {"email", "payment-card", "credential", "private-key", "home-path",
                          "phone", "ip-address", "policy-term"})
        for value in examples:
            self.assertNotIn(value, str(result))
        self.assertNotIn(sample, str(self.as_json("search", "tester")))
        self.write("scripts/tools/kit.json", '{"data_policy":{"flag_ip_addresses":false}}')
        self.write("docs/test.md", examples[-2])
        self.command("scan")

    def test_staged_and_worktree_are_distinct(self):
        self.baseline()
        sample = "secret" + "=syntheticvalue"
        p = self.write("docs/test.md", sample)
        self.git("add", "docs/test.md")
        p.write_text("clean copy", encoding="utf-8")
        self.assertEqual(self.as_json("scan")["findings"], [])
        found = self.as_json("scan", "--staged", expected=1)
        self.assertNotIn(sample, str(found))
        self.assertEqual(found["findings"][0]["rule"], "credential")
        self.assertIn("credential", str(self.as_json("check", "--changed", expected=1)))
        self.git("add", "docs/test.md")
        p.write_text(sample, encoding="utf-8")
        self.assertEqual(self.as_json("scan", "--staged")["findings"], [])
        self.command("scan", expected=1)

    def test_policy_masks_index_and_context(self):
        self.case("sample-name")
        self.write("scripts/tools/kit.json", json.dumps({"data_policy": {"blocked_terms": ["sample-name"]}}))
        for args in (("index",), ("context", "sample-name")):
            self.assertNotIn("sample-name", str(self.as_json(*args)))
            self.assertNotIn("sample-name", self.command(*args)[0])

    def test_staged_policy_ignores_later_edits(self):
        self.write("scripts/tools/kit.json", json.dumps({"data_policy": {"blocked_terms": ["hidden word"]}}))
        self.baseline()
        self.write("docs/example.md", "hidden word")
        self.git("add", "docs")
        self.write("scripts/tools/kit.json", "{}")
        self.command("scan")
        for args in (("scan", "--staged"), ("check", "--changed")):
            self.assertIn("policy-term", str(self.as_json(*args, expected=1)))

    def test_changed_query_index_cannot_drop_link(self):
        self.write("queries/sample.sql", "-- example")
        index = self.write("queries/README.md", "[Example](sample.sql)")
        self.baseline()
        index.write_text("No links", encoding="utf-8")
        self.assertIn("missing query index", self.command("check", "--changed", expected=1)[1])

    def test_tracked_private_file_is_rejected(self):
        self.baseline()
        self.write("incidents/2026/2026-01-01-test/logs/export.csv", "private result")
        self.git("add", "-f", "incidents")
        result = self.as_json("scan", "--staged", expected=1)
        self.assertEqual(result["findings"][0]["rule"], "local-only-file")
        self.assertNotIn("private result", str(result))

    def test_kit_in_subfolder_of_a_larger_repository(self):
        outer = self.root
        self.write("other/notes.md", "secret" + "=outsidevalue")
        self.root = outer / "kit"
        self.write("docs/errors.md", "| ERR-20260101-001 | example |\n")
        self.git("-C", str(outer), "init", "-q")
        self.git("-C", str(outer), "add", ".")
        self.git("-C", str(outer), "commit", "-qm", "temporary baseline")
        self.assertTrue(kit.doctor.repository(self.root))
        self.assertFalse(kit.doctor.repository(outer.parent))
        self.command("check", "--changed")
        (outer / "other/notes.md").write_text("secret" + "=changedvalue", encoding="utf-8")
        self.git("-C", str(outer), "add", "other")
        self.assertEqual(self.as_json("scan", "--staged")["findings"], [])
        self.write("docs/test.md", "secret" + "=syntheticvalue")
        self.git("add", "docs/test.md")
        found = self.as_json("scan", "--staged", expected=1)
        self.assertEqual([h["path"] for h in found["findings"]], ["docs/test.md"])
        self.assertIn("docs/test.md", self.command("check", "--changed", expected=1)[1])

    def test_locked_file_reports_a_clear_error(self):
        def locked(*args, **kwargs):
            raise PermissionError("in use")
        with mock.patch.object(kit.catalog, "sync", locked):
            message = self.command("config", "--apply", expected=2)[1]
        self.assertIn("locked or read-only", message)

    def test_legacy_code_page_output_does_not_crash(self):
        raw = BytesIO()
        stream = TextIOWrapper(raw, encoding="cp1252", errors="strict")
        with mock.patch.object(kit.sys, "stdout", stream), mock.patch.object(kit, "ASCII_JSON", False):
            kit.safe_streams()
            print("caf\u00e9 \u00b7 \u015f")
            self.assertTrue(kit.ASCII_JSON)
            stream.flush()
        self.assertIn(b"?", raw.getvalue())

    def test_linked_search_folder_is_reported(self):
        self.write("outside/page.md", "body")
        link_folder(self.root / "queries", self.root / "outside")
        self.assertIn("queries: reached through a link", self.command("check")[1])

    def test_link_anchors_are_checked(self):
        self.write("docs/a.md", "# A\n## Real heading\n## Real heading\n## `Code` and [link](index.md): x\n"
                   "<!--\n## Hidden\n-->\n````\n```\n## Fenced\n```\n````\n## After fence\n")
        good = ("[1](a.md#real-heading) [2](a.md#real-heading-1) [3](a.md#code-and-link-x) "
                "[4](a.md#after-fence) [5](#index)")
        self.write("docs/index.md", f"# Index\n{good}\n")
        self.command("check")
        self.write("docs/index.md", f"# Index\n{good} [6](a.md#hidden) [7](a.md#fenced) [8](#nope)\n")
        errors = self.command("check", expected=1)[1]
        for broken in ("a.md#hidden", "a.md#fenced", "#nope"):
            self.assertIn(f"broken anchor {broken}", errors)
        self.assertNotIn("real-heading", errors)

    def test_agents_routes_are_checked(self):
        self.write("docs/wiki/method/working-method.md", "## The four steps\n## Hypotheses\n")
        self.write("docs/guide.md", "## Rules\n")
        self.write("AGENTS.md", "| Task | Start |\n| --- | --- |\n"
                   "| Investigate | working-method.md#the-four-steps and #hypotheses, docs/guide.md#rules |\n")
        self.command("check")
        self.write("AGENTS.md", "| Task | Start |\n| --- | --- |\n"
                   "| Investigate | working-method.md#the-four-steps and #gone, docs/guide.md#rules |\n")
        self.assertIn("broken route working-method.md#gone", self.command("check", expected=1)[1])

    def test_changed_includes_untracked_and_deleted_targets(self):
        page = self.write("docs/example.md", "body")
        self.write("docs/index.md", "[Example](example.md)")
        self.baseline()
        self.command("check", "--changed")
        self.write("docs/extra.md", "[bad](bad.md)")
        self.assertIn("bad.md", self.command("check", "--changed", expected=1)[1])
        page.unlink()
        self.assertIn("example.md", self.command("check", "--changed", expected=1)[1])

    def test_changed_keeps_global_ids(self):
        self.case()
        self.baseline()
        folder = self.case("beta")
        path = self.root / folder / "README.md"
        path.write_text(path.read_text(encoding="utf-8").replace("beta", "alpha"))
        self.assertIn("duplicate incident ID", self.command("check", "--changed", expected=1)[1])

    def test_full_review_only_warnings(self):
        self.case(day="2000-01-01")
        self.write("docs/index.md", "[Errors](errors.md)")
        self.write("docs/orphan.md", "standalone")
        self.write("queries/README.md", "[First](a.sql) [Second](b.sql)")
        for name in ("a.sql", "b.sql"):
            self.write("queries/" + name, "-- test")
        warnings = self.as_json("check", "--full")["warnings"]
        for message in ("unreachable", "duplicate query", "active without update"):
            self.assertIn(message, str(warnings))
        self.assertEqual(self.as_json("check", "--quick")["warnings"], [])

    def test_non_git_modes_and_json_index(self):
        self.case()
        self.assertEqual(self.as_json("index")["cases"][0]["level"], "quick")
        self.assertIn("Git", self.as_json("scan", "--staged", expected=2)["error"])
        self.assertIn("Git", self.as_json("check", "--changed", expected=2)["error"])


if __name__ == "__main__":
    unittest.main()
