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
        width = build_art.measurer()
        for m in build_art.masters([]):
            with self.subTest(master=m.name):
                self.assertEqual(build_art.problems(m, width), [])

    def test_good(self):
        self.assertEqual(self.found(GOOD), "")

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
