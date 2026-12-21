"""Local files and Git scope. Never follow symlinks into evidence directories."""

from pathlib import Path
import os
import subprocess

QUERY_EXTENSIONS = {".sql", ".spl", ".esql", ".kql", ".logql", ".cwl", ".ddq"}
PRIVATE = {"logs", "outbox", "cache", "inbox"}


def private(path):
    return path != Path("inbox/README.md") and bool(PRIVATE.intersection(path.parts))


def local_file(root, path):
    return (not path.is_absolute() and ".." not in path.parts
            and not any((root / p).is_symlink() for p in (path, *path.parents))
            and (root / path).is_file())


def linked(base):
    """True when the folder is reached through a symlink or junction.

    Case is ignored: Windows and macOS file systems may report a different case for the same
    folder, which is not a link."""
    return base.is_symlink() or str(base.resolve()).casefold() != str(base).casefold()


def redirected(root, part):
    """True when root/part is a symlink or resolves outside its own place (a Windows junction)."""
    target = root / part
    return target.is_symlink() or str(target.resolve()).casefold() != str(root.resolve() / part).casefold()


def walk(root, folders):
    for folder in folders:
        base = root / folder
        if linked(base):
            continue
        for directory, dirs, names in os.walk(base):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".")
                             and d not in PRIVATE | {"__pycache__"})
            for name in sorted(names):
                path = Path(directory, name)
                if not path.is_symlink() and path.is_file():
                    yield path.relative_to(root)


def git(root, *args):
    try:
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(root), *args], stderr=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError("cannot read Git state at the kit root") from exc


def repository(root):
    """True when the kit root is inside a Git work tree, also as a subfolder of a larger repository."""
    try:
        return git(root, "rev-parse", "--is-inside-work-tree").strip() == b"true"
    except ValueError:
        return False


def paths(root, *args):
    return {Path(os.fsdecode(f)) for f in git(root, *args, "-z").split(b"\0") if f}


def changes(root, staged=False):
    if not repository(root):
        raise ValueError("this mode requires a Git checkout")
    if git(root, "ls-files", "-u"):
        raise ValueError("resolve unmerged Git paths before checking changes")
    # --relative keeps paths relative to the kit root and drops changes outside it;
    # ls-files is relative to the kit root already.
    modified = paths(root, "diff", "--cached", "--no-renames", "--name-only", "--relative")
    if not staged:
        modified |= paths(root, "diff", "--no-renames", "--name-only", "--relative")
        modified |= paths(root, "ls-files", "--others", "--exclude-standard")
    return modified
