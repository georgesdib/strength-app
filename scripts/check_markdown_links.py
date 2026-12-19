#!/usr/bin/env python3
"""Check that local Markdown links in the portfolio resolve to existing paths.

The documentation policy keeps relative Markdown links inside one repository and uses
absolute GitHub URLs for links that cross repositories. This check validates only the
relative links: they are deterministic, need no network, and cover the file-path drift
that moving or renaming a document creates. External URLs (including absolute GitHub
URLs) are skipped. Fragments and query strings are stripped before the path is resolved.

Run from the portfolio repository root:

    python3 scripts/check_markdown_links.py
    python3 scripts/check_markdown_links.py README.md docs/README.md

With no arguments every Markdown file tracked by Git is checked. Submodule contents are
not included: Git lists only the submodule path, not its files.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
_INLINE_CODE_RE = re.compile(r"`+[^`\n]*`+")
_INLINE_LINK_RE = re.compile(
    r"!?\[[^\]]*\]\(\s*<?(?P<target>[^)\s>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
)
_REFERENCE_LINK_RE = re.compile(
    r"^[ \t]{0,3}\[[^\]]+\]:[ \t]*<?(?P<target>[^\s>]+)>?", re.MULTILINE
)


def _strip_code(text: str) -> str:
    """Blank out fenced code blocks and inline code, keeping line numbers."""
    lines: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence is not None:
            if stripped.startswith(fence) and not stripped.strip("`~ \t"):
                fence = None
            lines.append("")
            continue
        match = _FENCE_RE.match(line)
        if match is not None:
            fence = match.group(1)
            lines.append("")
            continue
        lines.append(_INLINE_CODE_RE.sub("", line))
    return "\n".join(lines)


def _is_local_target(target: str) -> bool:
    """Return whether a Markdown target names a local path rather than an external URL."""
    if not target or target.startswith("#") or target.startswith("//"):
        return False
    if _SCHEME_RE.match(target):
        return False
    return bool(urlsplit(target).path)


def iter_local_links(text: str) -> list[tuple[int, str]]:
    """Return ``(line_number, target)`` for every local link target in Markdown text."""
    cleaned = _strip_code(text)
    links: list[tuple[int, str]] = []
    for pattern in (_INLINE_LINK_RE, _REFERENCE_LINK_RE):
        for match in pattern.finditer(cleaned):
            target = match.group("target")
            if _is_local_target(target):
                links.append((cleaned.count("\n", 0, match.start()) + 1, target))
    links.sort()
    return links


def check_file(path: Path, root: Path) -> list[tuple[Path, int, str]]:
    """Return broken local links in one Markdown file."""
    problems: list[tuple[Path, int, str]] = []
    for line, target in iter_local_links(path.read_text(encoding="utf-8")):
        raw_path = unquote(urlsplit(target).path)
        if raw_path.startswith("/"):
            resolved = (root / raw_path.lstrip("/")).resolve()
        else:
            resolved = (path.parent / raw_path).resolve()
        if not resolved.exists():
            problems.append((path, line, target))
    return problems


def tracked_markdown_files(root: Path) -> list[Path]:
    """Return the Markdown files tracked by Git, excluding submodule contents."""
    completed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--", "*.md"],
        check=True,
        capture_output=True,
    )
    return sorted(
        root / entry for entry in completed.stdout.decode("utf-8").split("\0") if entry
    )


def collect_files(root: Path, arguments: list[str]) -> list[Path]:
    """Resolve command-line paths to Markdown files, defaulting to tracked files."""
    if not arguments:
        return tracked_markdown_files(root)
    files: list[Path] = []
    for argument in arguments:
        path = Path(argument)
        if not path.is_absolute():
            path = root / path
        if path.is_dir():
            files.extend(sorted(path.rglob("*.md")))
        elif path.is_file():
            files.append(path)
        else:
            raise FileNotFoundError(f"not a file or directory: {argument}")
    return files


def check_files(root: Path, files: list[Path]) -> list[tuple[Path, int, str]]:
    """Return broken local links across the given Markdown files."""
    problems: list[tuple[Path, int, str]] = []
    for path in files:
        problems.extend(check_file(path, root))
    return problems


def main(argv: list[str] | None = None) -> int:
    """Check local links and return a process exit code."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    files = collect_files(ROOT, arguments)
    problems = check_files(ROOT, files)
    for path, line, target in problems:
        relative = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        print(f"{relative}:{line}: broken local link: {target}")
    if problems:
        print(f"{len(problems)} broken local Markdown link(s)", file=sys.stderr)
        return 1
    print(f"Checked {len(files)} Markdown file(s); no broken local links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
