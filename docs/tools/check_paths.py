"""Check the citations in the agent documentation.

Fails on a cited path that does not exist, a line number past the end of its
file, or a claim (paragraph, list item or table row) that cites no path.

A path is written in backticks from the repo root, optionally with :line.
<placeholder> and * are matched as globs. A token starting with / is a URL route.
Markdown link targets are resolved from the file that holds them.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Created by the setup steps in README.md, so absent from a fresh clone.
CREATED_BY_SETUP = {"odoo.conf", ".odoo-data", ".venv"}
EXTENSIONS = (
    ".py", ".js", ".xml", ".scss", ".css", ".csv", ".md", ".txt", ".toml",
    ".conf", ".json", ".sh", ".cfg", ".po", ".pot",
)

TICKED = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)")
NEW_CLAIM = re.compile(r"^\s*([-*] |\d+\. |\|)")


def as_path(token):
    """Return (path, line) if a backtick token cites a file or folder, else None."""
    if " " in token or token.startswith(("/", "http", "-")) or "://" in token:
        return None
    match = re.fullmatch(r"(.*?)(?::(\d+)(?:-(\d+))?)?", token)
    path, start, end = match.groups()
    if "/" not in path and not path.endswith(EXTENSIONS) and path not in CREATED_BY_SETUP | {"odoo-bin"}:
        return None
    return path, int(end or start or 0)


def check_target(base, path, line):
    pattern = re.sub(r"<[^>]*>", "*", path).rstrip("/")
    if pattern in CREATED_BY_SETUP:
        return None
    if "*" in pattern:
        return None if next(base.glob(pattern), None) else "matches nothing"
    target = base / pattern
    if not target.exists():
        return "does not exist"
    if line and (not target.is_file() or line > len(target.read_bytes().splitlines())):
        return f"has no line {line}"
    return None


def claims(text):
    """Yield (line number, text) for each paragraph, list item and table row."""
    block, first, fenced = [], 0, False
    lines = [*text.splitlines(), ""]
    for number, line in enumerate(lines, 1):
        fence = line.lstrip().startswith("```")
        heading = line.startswith("#")
        table_head = line.startswith("|") and number < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[number])
        rule = re.match(r"^\|[\s:|-]+\|?$", line)
        boundary = fence or heading or table_head or rule or not line.strip()
        if block and (boundary or (not fenced and NEW_CLAIM.match(line))):
            yield first, " ".join(block)
            block = []
        if fence:
            fenced = not fenced
        elif not fenced and not boundary:
            first = first if block else number
            block.append(line)


def check(doc):
    text = doc.read_text(encoding="utf-8")
    errors, cited = [], 0
    for number, line in enumerate(text.splitlines(), 1):
        targets = [(ROOT, found) for token in TICKED.findall(line) if (found := as_path(token))]
        for link in LINK.findall(line):
            if not link.startswith(("http", "#")):
                targets.append((doc.parent, (link.split("#")[0], 0)))
        for base, (path, at) in targets:
            cited += 1
            if problem := check_target(base, path, at):
                errors.append(f"{doc.relative_to(ROOT)}:{number}: {path} {problem}")
    for number, block in claims(text):
        if not (any(as_path(t) for t in TICKED.findall(block)) or LINK.search(block)):
            errors.append(f"{doc.relative_to(ROOT)}:{number}: no citation: {block[:80]}")
    return cited, errors


def main():
    docs = [Path(a).resolve() for a in sys.argv[1:]] or [
        ROOT / "AGENTS.md",
        ROOT / "docs/spec.md",
        *sorted((ROOT / "docs/specs").glob("*.md")),
    ]
    total, errors = 0, []
    for doc in docs:
        if not doc.is_file():
            errors.append(f"{doc.relative_to(ROOT)}: missing document")
            continue
        cited, found = check(doc)
        total += cited
        errors += found
    print("\n".join(errors + [f"{len(docs)} documents, {total} citations, {len(errors)} problems"]))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
