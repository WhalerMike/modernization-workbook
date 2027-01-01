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
        patterns = config["project"]["resources"]
        published = (REPO / "data/site-addresses.txt").read_text(encoding="utf-8").split()
        svgs = [a for a in published
                if a.startswith("docs/images/") and "/svg/" in a and a.endswith(".svg")]
        self.assertTrue(svgs)
        self.assertEqual([a for a in svgs if not any(fnmatch.fnmatch(a, p) for p in patterns)], [])


if __name__ == "__main__":
    unittest.main()
