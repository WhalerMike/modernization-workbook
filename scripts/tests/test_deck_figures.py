"""presentations/_build/figures.json puts approved, existing figures into the decks."""
import importlib.util
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
KIT = REPO / "presentations/_build"
DATA = json.loads((KIT / "figures.json").read_text(encoding="utf-8"))
ENTRIES = [(deck, e) for deck, entries in DATA.items() for e in entries]


class DeckFigures(unittest.TestCase):
    def test_every_figure_exists_and_its_master_is_approved(self):
        for deck, e in ENTRIES:
            with self.subTest(deck=deck, slide=e["slide"]):
                self.assertTrue((REPO / e["figure"]).is_file(), e["figure"])
                master = REPO / e["figure"].replace("/art/", "/masters/").replace(".png", ".svg")
                text = master.read_text(encoding="utf-8")
                self.assertRegex(text, r"<desc[^>]*>\s*\S")
                self.assertRegex(text[:4000], r"status[\"'>:= ]+approved")

    def test_crop_is_inside_the_figure_and_keeps_its_shape(self):
        for deck, e in ENTRIES:
            with self.subTest(deck=deck, slide=e["slide"]):
                head = (REPO / e["figure"]).read_bytes()[16:24]
                width, height = int.from_bytes(head[:4], "big"), int.from_bytes(head[4:], "big")
                left, top, right, bottom = e["crop"]
                self.assertTrue(0 <= left < right <= width and 0 <= top < bottom <= height)
                x, y, w, h = e["box"]
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 13.34 and y + h <= 7.5)
                self.assertAlmostEqual((right - left) / (bottom - top) / (w / h), 1, delta=0.02)

    def test_every_deck_has_a_build_script(self):
        scripts = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "presentations").glob("*/build.js"))
        self.assertEqual([d for d in DATA if not re.search(rf"\b{re.escape(d)}\b", scripts)], [])

    @unittest.skipUnless(importlib.util.find_spec("lxml"), "needs lxml")
    def test_alt_text_is_read_from_the_master(self):
        spec = importlib.util.spec_from_file_location("figures", KIT / "figures.py")
        figures = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(figures)
        self.assertTrue(all(len(figures.alt_text(e["figure"])) > 40 for _, e in ENTRIES))


if __name__ == "__main__":
    unittest.main()
