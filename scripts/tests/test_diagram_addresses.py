"""Every drawn diagram's published address is kept by a resource pattern.

When a redrawn figure replaces an older diagram, its page stops linking the
older SVG, and Quarto then publishes the file only if `_quarto.yml` names it
under `resources:`. Without a pattern the site build drops the address and
scripts/newlook/assemble.py stops the deploy, after the merge.
"""
import fnmatch
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]


class DiagramAddresses(unittest.TestCase):
    def test_published_svg_diagrams_match_a_resource_pattern(self):
        config = yaml.safe_load((REPO / "_quarto.yml").read_text(encoding="utf-8"))
        # A leading slash means "from the project folder" to Quarto.
        patterns = [p.lstrip("/") for p in config["project"]["resources"]]
        published = (REPO / "data/site-addresses.txt").read_text(encoding="utf-8").split()
        svgs = [a for a in published
                if a.startswith("docs/images/") and "/svg/" in a and a.endswith(".svg")]
        self.assertTrue(svgs)
        self.assertEqual([a for a in svgs if not any(fnmatch.fnmatch(a, p) for p in patterns)], [])

    def test_diagram_pattern_does_not_reach_the_archive(self):
        """Quarto matches a pattern without a leading slash at any depth, archive/ included."""
        config = yaml.safe_load((REPO / "_quarto.yml").read_text(encoding="utf-8"))
        pattern = "docs/images/diagrams/*/svg/*.svg"
        self.assertIn("/" + pattern, config["project"]["resources"])
        self.assertNotIn(pattern, config["project"]["resources"])


if __name__ == "__main__":
    unittest.main()
