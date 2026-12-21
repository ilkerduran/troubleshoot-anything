"""Local troubleshooting tools. Run python3 scripts/tools/kit.py --help."""

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ASCII_JSON = False  # set by safe_streams() when stdout is not UTF-8

from modules import catalog, config, doctor, incidents, reporting, search, security, setup, validation
from modules.common import walk


class InvalidCases(ValueError):
    """Keep the original nonzero status for malformed incident headers."""


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name, help_text):
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        return sub

    index = command("index", "active cases or a year view")
    index.add_argument("--year", help="all cases opened in YYYY")
    find = command("search", "rank local files matching every literal term")
    find.add_argument("terms", nargs="+")
    find.add_argument("--limit", type=int)
    command("context", "summarize one case").add_argument("incident")
    command("status", "report current project counts")
    command("doctor", "inspect setup and report the next step without writing")
    init = command("init", "preview missing directories, starter pages and settings")
    init.add_argument("--templates", help="trusted local clean kit of the same version")
    init.add_argument("--apply", action="store_true", help="apply the setup plan")
    sync = command("config", "preview settings derived from project tables")
    sync.add_argument("--remove-tool", help="retire one saved monitoring label absent from catalogs")
    sync.add_argument("--remove-engine", help="retire one saved engine label absent from catalogs")
    sync.add_argument("--apply", action="store_true", help="confirm writing updated kit.json")
    scan = command("scan", "check local files for sensitive data")
    scan.add_argument("--staged", action="store_true", help="inspect staged Git blobs only")
    check = command("check", "validate the working copy")
    modes = check.add_mutually_exclusive_group()
    for mode in ("full", "quick", "changed"):
        modes.add_argument("--" + mode, dest="mode", action="store_const", const=mode)
    check.set_defaults(mode="full")
    args = parser.parse_args(argv)
    if args.command == "index" and args.year is not None and (
            len(args.year) != 4 or not args.year.isdigit()):
        parser.error("--year requires four digits")
    if args.command == "search" and args.limit is not None and not 1 <= args.limit <= 100:
        parser.error("--limit must be 1 through 100")
    return args


def run(root, args, settings):
    name = args.command
    limits = settings["automation"]
    if name == "doctor":
        return doctor.diagnose(root, settings)
    if name == "init":
        return setup.initialize(root, settings, args.apply, args.templates)
    if name == "config":
        return catalog.sync(root, settings, args.apply, args.remove_tool, args.remove_engine)
    if name == "check":
        return validation.validate(root, settings, args.mode)
    if name == "scan":
        return security.scan(root, settings["data_policy"], staged=args.staged)
    if name == "search":
        return search.search(root, " ".join(args.terms), settings, args.limit or limits["search_limit"])

    issues = []
    cases = incidents.collect(root, issues)
    if issues:
        raise InvalidCases("\n".join(issues))
    if name == "index":
        return {"cases": [
            {**case.fields, "level": case.fields.get("level", "standard"),
             "path": case.path.as_posix(), "errors": case.errors}
            for case in incidents.selected(cases, args.year)
        ]}
    if name == "context":
        return reporting.context(root, cases, args.incident, limits["context_limit"])
    references = set(walk(root, ["docs/reference"]))
    references.update([Path("docs/wiki/known-issues.md"), Path("docs/wiki/pending-work.md")])
    current = {**settings, **catalog.labels(root, settings)}
    return reporting.status(root, cases, current, validation.documents(root, references))


def display(name, result):
    if name == "index":
        incidents.render(result["cases"])
    elif name == "search":
        print(f"{result['total']} matching files")
        for hit in result["matches"]:
            print(f"{hit['path']}:{hit['line']}  {hit['excerpt']}")
    elif name == "scan":
        print(f"{result['checked']} checked, {result['skipped']} skipped, "
              f"{len(result['findings'])} findings")
        for hit in result["findings"]:
            print(f"{hit['path']}:{hit['line']}: {hit['rule']}", file=sys.stderr)
    elif name == "check":
        print(f"{result['cases']} cases, {len(result['issues'])} issues, "
              f"{len(result['warnings'])} reminders, {result['skipped']} scan skips")
        for key in ("issues", "warnings"):
            for message in result[key]:
                print(f"{key}: {message}", file=sys.stderr)
    else:
        for key, value in result.items():
            label = key.replace("_", " ").capitalize()
            if isinstance(value, dict):
                value = ", ".join(f"{k} {v}" for k, v in value.items())
            if isinstance(value, list):
                print(f"{label} ({len(value)})")
                for item in value:
                    if isinstance(item, dict):
                        item = " | ".join(str(v) for v in item.values())
                    print(f"  {item}")
            else:
                print(f"{label}: {value}")


def main(root, argv=None):
    args = parse(argv)
    root = root.resolve()
    settings = config.DEFAULTS
    try:
        try:
            settings = config.load(root, staged=getattr(args, "staged", False))
        except (ValueError, OSError):
            if args.command != "doctor":
                raise
            result = doctor.diagnose(root, settings, invalid_settings=True)
        else:
            result = run(root, args, settings)
        if args.command in {"check", "status", "context", "index", "config", "doctor", "init"}:
            result = security.redact(result, settings["data_policy"])
        if args.json:
            print(json.dumps(result, ensure_ascii=ASCII_JSON))
        else:
            display(args.command, result)
        return int(bool(result.get("issues") or result.get("findings")))
    except (ValueError, OSError) as exc:
        if isinstance(exc, ValueError):
            message = str(exc)
        elif isinstance(exc, PermissionError):
            # Typical on Windows: an editor or sync client (OneDrive) holds the file open.
            message = ("a repository file is locked or read-only; close the program using it "
                       "(editor, sync client) and retry")
        else:
            message = "cannot read a repository file"
        message = security.safe_text(message, settings["data_policy"])
        if args.json:
            print(json.dumps({"error": message}))
        else:
            print(f"Error: {message}", file=sys.stderr)
        return 1 if isinstance(exc, InvalidCases) else 2


def safe_streams():
    """Never crash on a character the console cannot show (Windows code pages before Python 3.15).

    Text output replaces such characters; JSON output switches to \\u escapes, which stay valid."""
    global ASCII_JSON
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    encoding = (getattr(sys.stdout, "encoding", None) or "").lower().replace("-", "")
    ASCII_JSON = encoding != "utf8"


if __name__ == "__main__":
    safe_streams()
    sys.exit(main(Path(__file__).resolve().parents[2]))
