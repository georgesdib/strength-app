#!/usr/bin/env python3
"""The iOS edge-contract fixtures are canonical here and pinned in both components.

The server and iOS test suites each load a byte-identical copy so the fake/server double and
the client test cannot drift from the real contract together. Run with:
`python3 -m unittest discover -s tests -v`.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "docs" / "contracts" / "fixtures" / "ios-edge-contract-fixtures.json"
COPIES = (
    ROOT / "strength-training-app" / "tests" / "fixtures" / "ios-edge-contract-fixtures.json",
    ROOT / "StrengthApp" / "StrengthAppTests" / "Fixtures" / "ios-edge-contract-fixtures.json",
)


class IOSContractFixtureTests(unittest.TestCase):
    """Canonical fixture content and its pinned component copies."""

    def test_fixture_is_valid_json_with_the_expected_cases(self) -> None:
        fixture = json.loads(CANONICAL.read_text(encoding="utf-8"))
        self.assertEqual(fixture["schema"], "ios-edge-contract-fixtures/v1")
        self.assertEqual(
            set(fixture["cases"]),
            {
                "device_revoked",
                "preserved_pairing_unknown",
                "idempotency_key_invalid",
                "plan_consumed",
                "finish_double_completion",
            },
        )

    def test_component_copies_match_the_canonical_fixture(self) -> None:
        canonical = CANONICAL.read_bytes()
        for copy in COPIES:
            if not copy.exists():
                self.skipTest(f"{copy.relative_to(ROOT)} is absent (submodule not checked out)")
            self.assertEqual(
                copy.read_bytes(),
                canonical,
                f"{copy.relative_to(ROOT)} has drifted from {CANONICAL.relative_to(ROOT)}",
            )


if __name__ == "__main__":
    unittest.main()
