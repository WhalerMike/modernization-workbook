"""The icon library (assets/icons/): its files, catalogs and aliases agree, the tool inserts icons
unaltered, its check catches an altered one, and every icon a diagram names exists.

    python -m unittest scripts/tests/test_icon_library.py -v
"""
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "assets" / "icons"))
import icon  # noqa: E402

DIAGRAMS = ROOT / "docs" / "images" / "diagrams"


def figure(*groups: str) -> str:
    return f'<svg xmlns="{icon.SVG_NS}" width="400" height="100">{"".join(groups)}</svg>'


class IconLibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = icon.Library()

    def problems(self, svg: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "f.svg"
            p.write_text(svg, encoding="utf-8")
            return icon.check_figure(self.lib, p)

    def test_library_is_consistent(self):
        self.assertEqual(icon.check_library(self.lib), [])

    def test_each_package_has_terms(self):
        for r in icon.read_csv(icon.PROVENANCE):
            self.assertTrue("diagrams" in r["terms"] or r["terms"].startswith("MIT License"), r["package"])
        used = {r["source_package"] for r in self.lib.icons.values() if r["source_package"]}
        self.assertLessEqual(used, {r["package"] for r in icon.read_csv(icon.PROVENANCE)})

    def test_every_icon_a_diagram_names_exists(self):
        names = {r["name"] for r in icon.read_csv(icon.DIAGRAM_NAMES)}
        for src in DIAGRAMS.glob("*/src/*.flow.yaml"):
            for name in re.findall(r"\bicon:\s*[\"']?([a-z0-9:_-]+)", src.read_text(encoding="utf-8")):
                with self.subTest(diagram=src.name, icon=name):
                    if name not in names:
                        self.lib.load(self.lib.resolve(name))

    def test_inserted_icons_pass(self):
        ids = ["microsoft:azure:key-vault", "microsoft:entra:id", "aws:kms", "microsoft:fabric:purview:48:color"]
        svg = figure(*(icon.group(self.lib, i, f"i{n}", n * 50, 10, 32) for n, i in enumerate(ids)),
                     icon.group(self.lib, "fmw:directory:active-directory", "s", 300, 10, 32))
        self.assertEqual(self.problems(svg), [])

    def test_two_icons_never_share_an_id(self):
        svg = figure(icon.group(self.lib, "microsoft:azure:key-vault", "a"), icon.group(self.lib, "microsoft:azure:key-vault", "b"))
        ids = re.findall(r'(?<![\w-])id="([^"]+)"', svg)
        self.assertEqual(len(ids), len(set(ids)))

    def test_altered_icons_fail(self):
        g = icon.group(self.lib, "microsoft:azure:key-vault", "k", 10, 10, 32)
        path = re.search(r' d="([^"]+)"', g)[1]
        cases = {
            "retyped path": g.replace(path, path[:-4] + "1Z", 1),
            "recolored": re.sub(r'stop-color="#[0-9a-fA-F]+"', 'stop-color="#123456"', g, count=1),
            "stretched": re.sub(r"scale\(([\d.]+)\)", r"scale(\1 0.5)", g),
            "flipped": g.replace("scale(", "scale(-"),
            "rotated": g.replace('transform="', 'transform="rotate(20) '),
            "faded": g.replace("<g ", '<g opacity="0.4" ', 1),
            "invented ID": g.replace("microsoft:azure:key-vault", "microsoft:azure:key-safe"),
            "used twice": g + g,
        }
        for name, svg in cases.items():
            with self.subTest(name):
                self.assertNotEqual(svg, g)
                self.assertTrue(self.problems(figure(svg)))

    def test_a_product_without_an_icon_is_refused(self):
        with self.assertRaises(SystemExit):
            self.lib.resolve("sharepoint")

    def test_an_invented_icon_is_refused(self):
        with self.assertRaises(SystemExit):
            self.lib.load("fluent:shield:48:filled")


if __name__ == "__main__":
    unittest.main()
