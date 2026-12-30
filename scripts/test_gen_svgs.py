#!/usr/bin/env python3
"""Checks for the profile card generator and README wiring."""
from __future__ import annotations

import os
import unittest

import gen_svgs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")

REQUIRED = (
    "Donovan Bonner",
    "Atlanta, GA",
    "Full-stack software engineer",
    "Building something new in stealth",
    "Swift-native consumer apps,",
    "ML",
    "Clean systems",
    "Shipping",
    "SwiftUI",
    "Pure Swift core",
    "Foundation only",
    "Data layer",
    "behind protocols",
    "Supabase / Postgres",
    "row-level security",
    "SQL tests",
    "About 540 unit tests",
    "Swift",
    "TypeScript",
    "Python",
    "Java",
    "C#",
    "C++",
)

FORBIDDEN = (
    "NeuroScan",
    "neuroscan",
    "brain-tumor",
    "brain tumor",
    "Cassandra",
    "contribution",
    "telemetry",
    "heatmap",
)


class GeneratorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        gen_svgs.write_assets()
        with open(os.path.join(ROOT, "assets", "card.svg"), encoding="utf-8") as f:
            cls.light = f.read()
        with open(
            os.path.join(ROOT, "assets", "dark", "card.svg"), encoding="utf-8"
        ) as f:
            cls.dark = f.read()
        with open(README, encoding="utf-8") as f:
            cls.readme = f.read()

    def test_cards_include_required_facts(self) -> None:
        for fact in REQUIRED:
            self.assertIn(fact, self.light)
            self.assertIn(fact, self.dark)

    def test_cards_omit_retired_topics(self) -> None:
        blob = self.light + self.dark + self.readme
        for term in FORBIDDEN:
            self.assertNotIn(term, blob)

    def test_themes_share_layout_and_differ_in_palette(self) -> None:
        self.assertIn(gen_svgs.THEMES["light"]["card"], self.light)
        self.assertIn(gen_svgs.THEMES["dark"]["card"], self.dark)
        self.assertNotEqual(self.light, self.dark)
        self.assertEqual(
            self.light.count("<rect"),
            self.dark.count("<rect"),
        )

    def test_readme_keeps_clickable_contacts_and_theme_pair(self) -> None:
        self.assertIn("I build consumer software with clean systems.", self.readme)
        self.assertIn("assets/card.svg", self.readme)
        self.assertIn("assets/dark/card.svg", self.readme)
        self.assertIn("prefers-color-scheme: dark", self.readme)
        self.assertIn("https://linkedin.com/in/donovanbonner1", self.readme)
        self.assertIn("https://x.com/donovanbonnerr", self.readme)
        self.assertIn("mailto:donovanbonner11@gmail.com", self.readme)

    def test_retired_assets_are_gone(self) -> None:
        retired = (
            "header.svg",
            "whoami.svg",
            "building.svg",
            "footer.svg",
            "s01.svg",
            "s02.svg",
        )
        for name in retired:
            self.assertFalse(
                os.path.exists(os.path.join(ROOT, "assets", name)), name
            )
            self.assertFalse(
                os.path.exists(os.path.join(ROOT, "assets", "dark", name)), name
            )


if __name__ == "__main__":
    unittest.main()
