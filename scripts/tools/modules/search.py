"""Literal, ranked local search with bounded, redacted excerpts."""

from .common import QUERY_EXTENSIONS, walk
from .security import safe_text


def search(root, query, config, limit):
    terms = set(query.casefold().split())
    if not terms:
        raise ValueError("enter at least one search term")
    matches = []
    for path in walk(root, config["search_folders"]):
        if "_template" in path.parts or path.suffix.lower() not in QUERY_EXTENSIONS | {".md"}:
            continue
        name = path.as_posix()
        text = (root / path).read_text(encoding="utf-8")
        source = name.casefold() + "\n" + text.casefold()
        if not all(term in source for term in terms):
            continue
        def score(line):
            folded = line.casefold()
            return (int(query.casefold() in folded), sum(t in folded for t in terms))
        lines = enumerate(text.splitlines(), 1)
        number, line = max(lines, key=lambda pair: score(pair[1]), default=(0, ""))
        path_score = score(name)
        rank = max(score(line), path_score)
        hit = {"path": safe_text(name, config["data_policy"]), "line": number,
               "excerpt": safe_text(line.strip(), config["data_policy"])[:200]}
        matches.append((rank, path_score, hit))
    matches.sort(key=lambda hit: (hit[0], hit[1]), reverse=True)
    return {"total": len(matches), "matches": [m[2] for m in matches[:limit]]}
