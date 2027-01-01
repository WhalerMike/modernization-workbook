"""The governed SVG masters keep their rules, and the checker catches a master that breaks one."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diagrams"))
import build_art  # noqa: E402

GOOD = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:fmw="https://whalermike.github.io/modernization-workbook/ns/figure" viewBox="0 0 1536 1024">
<title>A figure</title><desc>A long enough description of the figure for someone who cannot see it, naming its three panels in order.</desc>
<metadata><fmw:id>series/fig</fmw:id><fmw:status>draft</fmw:status><fmw:version>1</fmw:version><fmw:updated>2026-12-31</fmw:updated>
<fmw:used-in>docs/index.md, nowhere yet</fmw:used-in><fmw:source>A source</fmw:source></metadata>
<g id="one"><rect x="10" y="10" width="200" height="60"/><text x="20" y="40" font-size="16">Short</text><text x="20" y="60" font-size="16">Text</text></g>
<g id="two"><text x="20" y="140" font-size="16">b</text><text x="20" y="160" font-size="16">c</text></g>
<g id="three"><text x="20" y="240" font-size="16">d</text></g></svg>"""


class Masters(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.master = Path(self.tmp.name) / "series" / "masters" / "fig.svg"
        self.master.parent.mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def found(self, text, width=None):
        self.master.write_text(text.replace("docs/index.md, nowhere yet", "Not placed yet"), encoding="utf-8")
        return " | ".join(build_art.problems(self.master, width))

    def test_repository_masters(self):
        widths = {font: build_art.measurer(font) for font in build_art.FONTS}
        for m in build_art.masters([]):
            with self.subTest(master=m.name):
                self.assertEqual(build_art.problems(m, widths[build_art.font_of(m)]), [])

    def test_good(self):
        self.assertEqual(self.found(GOOD), "")

    def test_figure_icons(self):
        name = "fluent/key_32_filled.svg"
        file = build_art.ROOT / "assets" / "figure-icons" / name
        shapes = "".join(f'<path d="{p.get("d")}"/>' for p in build_art.ET.parse(file).getroot().iter()
                         if p.tag.endswith("}path"))
        sha = build_art.hashlib.sha256(file.read_bytes()).hexdigest()
        icon = f'<g id="icon" data-fmw-icon="{name}" data-fmw-icon-sha256="{sha}">{shapes}</g>'
        placed = GOOD.replace('<g id="two">', '<g id="two">' + icon)
        self.assertEqual(self.found(placed), "")
        self.assertIn("was altered", self.found(placed.replace('<path d="', '<path d="M0 0', 1)))
        self.assertIn("has changed", self.found(placed.replace(sha, "0" * 64)))
        self.assertIn("isn't in", self.found(placed.replace(name, "microsoft-365/nothing.svg")))

    def test_rules(self):
        for change, message in (
            (('<g id="one">', '<g id="one"><image href="x.png"/>'), "<image> isn't allowed"),
            (("<fmw:source>A source</fmw:source>", ""), "no fmw:source"),
            (("<fmw:id>series/fig", "<fmw:id>series/other"), "fmw:id must be"),
            (('<g id="two">', '<g id="one">'), "used more than once"),
            (('font-size="16">d', 'font-size="7">d'), "text smaller"),
            (("A source", "docs/no-such-page.md"), "doesn't exist"),
            ((">draft<", ">approved<"), "fmw:approved-by"),
        ):
            with self.subTest(rule=message):
                self.assertIn(message, self.found(GOOD.replace(*change)))

    def test_text_past_its_box(self):
        def width(text, size, weight):
            return len(text) * size * .5
        self.assertEqual(self.found(GOOD, width), "")
        self.assertIn("past its box", self.found(GOOD.replace("Short", "A line far too long for the card it is in"), width))

    def test_points(self):
        def width(text, size, weight):
            return len(text) * size * .5
        good = '<fmw:point id="one-claim" view="10 100 300 200" hide="one">This picture makes a single clear point.</fmw:point></metadata>'
        self.assertEqual(self.found(GOOD.replace("</metadata>", good), width), "")
        for change, message in (
            (("one-claim", "One Claim"), "lowercase-with-hyphens"),
            (("This picture makes a single clear point.", "Tickets"), "one full sentence"),
            (('hide="one"', 'hide="nine"'), "isn't in the master"),
            (("10 100 300 200", "10 100"), "view must be"),
            (("10 100 300 200", "10 100 3000 200"), "outside the figure"),
            (("10 100 300 200", "10 135 300 200"), "cuts through"),
        ):
            with self.subTest(rule=message):
                self.assertIn(message, self.found(GOOD.replace("</metadata>", good.replace(*change)), width))

    def test_point_leaves_out_what_it_hides(self):
        self.master.write_text(GOOD.replace("</metadata>", '<fmw:point id="p" view="10 100 300 200" hide="one">A point.</fmw:point></metadata>'), encoding="utf-8")
        root = build_art.ET.parse(self.master).getroot()
        out = Path(self.tmp.name) / "cut.svg"
        build_art.cut(self.master, build_art.points(root)[0], out)
        cut = build_art.ET.parse(out).getroot()
        self.assertEqual(build_art.layers(cut), ["two", "three"])
        self.assertEqual(cut.get("viewBox"), "10 100 300 200")

    def test_stale_png(self):
        text = GOOD.replace(">draft<", ">approved<").replace("<fmw:source>", "<fmw:approved-by>Editor</fmw:approved-by><fmw:source>")
        self.assertIn("isn't built", self.found(text))
        png = build_art.art(self.master)
        png.parent.mkdir()

        def chunk(kind, body):
            return len(body).to_bytes(4, "big") + kind + body + b"\0\0\0\0"
        png.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"tEXt", build_art.KEY.encode() + b"\0" + build_art.digest(self.master).encode()))
        self.assertEqual(self.found(text), "")
        self.assertIn("another version", self.found(text.replace("Short", "Shorter")))

    def test_drafts_stay_out_of_art(self):
        r = subprocess.run([sys.executable, str(Path(build_art.__file__)), "--drafts"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
