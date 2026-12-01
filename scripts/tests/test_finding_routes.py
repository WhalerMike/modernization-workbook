"""The assessment kits' finding routes point at pages and sections that exist.

examples/start-kit/config/finding-routes.json routes each Start Kit result-assessment rule, and
examples/zta-results/config/finding-families.json each Zero Trust Assessment finding family, to
the workbook page that remediates it. A renamed page or heading would leave a report pointing
nowhere, so every page and #section is checked here.
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "newlook"))
import build_context as bctx  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
START_KIT_ROUTES = REPO / "examples/start-kit/config/finding-routes.json"
ZTA_FAMILIES = REPO / "examples/zta-results/config/finding-families.json"
RULES = REPO / "examples/start-kit/powershell/FMPResultAssessment/FMPResultAssessment.psm1"


def section_ids(text: str) -> set[str]:
    """The identifiers a page source's sections have: explicit {#id} ones and Pandoc's automatic ones."""
    ids = set(re.findall(r"\{#([\w.-]+)", text))
    for _level, title, attrs in bctx.HEADING.findall(text):
        if not attrs or "#" not in attrs:
            ids.add(bctx.auto_id(title))
    return ids


def check_link(case: unittest.TestCase, link: str, where: str) -> None:
    path, _, anchor = link.partition("#")
    page = REPO / path
    case.assertTrue(page.is_file(), f"{where}: no page {path}")
    if anchor:
        case.assertIn(anchor, section_ids(page.read_text(encoding="utf-8")), f"{where}: {path} has no #{anchor}")


class StartKitRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.routes = json.loads(START_KIT_ROUTES.read_text(encoding="utf-8"))["routes"]
        psm1 = RULES.read_text(encoding="utf-8")
        table = psm1.split("$script:FMPAssessmentRules = [ordered]@{", 1)[1].split("\n}", 1)[0]
        cls.rules = re.findall(r"^\s*'([A-Z-]+)'\s*=", table, re.M)

    def test_one_route_per_rule(self) -> None:
        self.assertEqual(len(self.rules), 18)
        self.assertEqual(sorted(self.routes), sorted(self.rules))

    def test_every_route_is_complete(self) -> None:
        for rule, r in self.routes.items():
            for key in ("page", "owner", "ready", "evidence"):
                self.assertTrue(r.get(key), f"{rule}: no {key}")
            self.assertIn(r.get("confidence"), ("high", "low"), rule)

    def test_pages_and_sections_exist(self) -> None:
        for rule, r in self.routes.items():
            for link in [r["page"], *r.get("alsoSee", [])]:
                check_link(self, link, rule)

    def test_evidence_quotes_are_on_their_lines(self) -> None:
        for rule, r in self.routes.items():
            for ev in r["evidence"]:
                m = re.match(r"(.+?):(\d+) — (.+)$", ev)
                self.assertTrue(m, f"{rule}: evidence must be path:line — quote, got {ev!r}")
                lines = (REPO / m.group(1)).read_text(encoding="utf-8").splitlines()
                line = lines[int(m.group(2)) - 1]
                quote = m.group(3).strip().strip("\"'").rstrip("…").strip()
                self.assertIn(quote.lower(), line.lower(), f"{rule}: {ev}")


class ZtaFamilies(unittest.TestCase):
    def test_pages_and_sections_exist(self) -> None:
        families = json.loads(ZTA_FAMILIES.read_text(encoding="utf-8"))["families"]
        for name, f in families.items():
            for link in [f["page"], *f.get("alsoSee", [])]:
                check_link(self, link, name)


if __name__ == "__main__":
    unittest.main()
