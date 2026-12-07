#!/usr/bin/env python3
"""Every portfolio document lives on one of the six shelves.

The taxonomy is defined in `docs/DOCUMENTATION.md`. A document placed at the `docs/` root
other than the index and the policy page is almost always a mistake: it bypasses the shelf
its reader would look in and it is invisible to the shelf indexes. This test is the cheap
guard against that drift; run it with `python3 -m pytest tests/` after adding or moving a
document.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs"

# Shelf directories: user guides live with their component, so the portfolio has no guides/.
SHELVES = {"agent", "contracts", "decisions", "operations", "history", "plans"}

# The two pages that legitimately sit at the docs root: the shelf map and the policy.
ENTRY_POINTS = {"README.md", "DOCUMENTATION.md"}


def test_every_document_is_on_a_shelf() -> None:
    stray = []
    for path in sorted(ROOT.rglob("*.md")):
        relative = path.relative_to(ROOT)
        if relative.as_posix() in ENTRY_POINTS:
            continue
        if relative.parts[0] in SHELVES:
            continue
        stray.append(relative.as_posix())
    assert stray == [], (
        "documents outside a shelf: " + ", ".join(stray)
        + " (see docs/DOCUMENTATION.md, 'Documentation taxonomy')"
    )


def test_shelves_are_the_documented_ones() -> None:
    policy = (ROOT / "DOCUMENTATION.md").read_text(encoding="utf-8")
    for shelf in SHELVES:
        assert f"docs/{shelf}/" in policy, f"{shelf} is not named in the taxonomy table"
