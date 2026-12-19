#!/usr/bin/env python3
"""Tests for the local Markdown link checker.

Run from the portfolio repository root:

    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "check_markdown_links.py"
SPEC = importlib.util.spec_from_file_location("check_markdown_links", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
check_markdown_links = importlib.util.module_from_spec(SPEC)
sys.modules["check_markdown_links"] = check_markdown_links
SPEC.loader.exec_module(check_markdown_links)


class CheckMarkdownLinksTests(unittest.TestCase):
    """Exercise local link extraction, resolution and reporting."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.doc = self.write("docs/README.md", "# Docs\n")

    def write(self, relative: str, body: str) -> Path:
        """Create a fixture file below the temporary repository root."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return path

    def problems(self) -> list[tuple[Path, int, str]]:
        """Return the broken local links found in the fixture document."""
        return check_markdown_links.check_files(self.root, [self.doc])

    def test_existing_relative_link_passes(self) -> None:
        self.write("docs/guide.md", "# Guide\n")
        self.doc.write_text("# Docs\n\n[guide](guide.md)\n", encoding="utf-8")
        self.assertEqual(self.problems(), [])

    def test_missing_relative_link_is_reported_with_line_number(self) -> None:
        self.doc.write_text("# Docs\n\n[missing](missing.md)\n", encoding="utf-8")
        self.assertEqual(self.problems(), [(self.doc, 3, "missing.md")])

    def test_directory_link_passes(self) -> None:
        (self.root / "docs" / "archive").mkdir()
        self.doc.write_text("[archive](archive/)\n", encoding="utf-8")
        self.assertEqual(self.problems(), [])

    def test_external_and_anchor_links_are_skipped(self) -> None:
        body = (
            "# Docs\n"
            "[web](https://example.com/page) [mail](mailto:a@example.com)\n"
            "[section](#docs) [protocol-relative](//example.com/x)\n"
        )
        self.doc.write_text(body, encoding="utf-8")
        self.assertEqual(self.problems(), [])

    def test_fenced_and_inline_code_links_are_skipped(self) -> None:
        body = (
            "# Docs\n"
            "```markdown\n[missing](missing.md)\n```\n"
            "`[inline](inline.md)`\n"
        )
        self.doc.write_text(body, encoding="utf-8")
        self.assertEqual(self.problems(), [])

    def test_reference_definition_is_checked(self) -> None:
        self.doc.write_text("# Docs\n\n[guide]: missing.md\n", encoding="utf-8")
        self.assertEqual(self.problems(), [(self.doc, 3, "missing.md")])

    def test_fragment_and_query_are_stripped_before_resolving(self) -> None:
        self.write("docs/guide.md", "# Guide\n")
        self.doc.write_text("[guide](guide.md#guide?view=1)\n", encoding="utf-8")
        self.assertEqual(self.problems(), [])

    def test_percent_encoded_path_is_decoded(self) -> None:
        self.write("docs/my guide.md", "# Guide\n")
        self.doc.write_text("[guide](my%20guide.md)\n", encoding="utf-8")
        self.assertEqual(self.problems(), [])

    def test_missing_image_target_is_reported(self) -> None:
        self.doc.write_text("![diagram](missing.png)\n", encoding="utf-8")
        self.assertEqual(self.problems(), [(self.doc, 1, "missing.png")])


if __name__ == "__main__":
    unittest.main()
