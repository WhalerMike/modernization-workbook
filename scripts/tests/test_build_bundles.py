"""Tests for scripts/build_bundles.py: the chapter files (--chapters).

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build_bundles as bb  # noqa: E402


class ChapterBundles(unittest.TestCase):
    def setUp(self):
        self.rules = bb.RenderRules()
        self.bundles = bb.load_bundles(self.rules)
        self.site = Path("/site")
        self.chapters = bb.chapter_bundles(self.bundles, self.site, "Default subtitle")

    def by_page(self, page: str) -> bb.Bundle:
        return next(c for c in self.chapters if c.pages == [bb.REPO / page])

    def test_one_file_per_bundled_page(self):
        pages = {p for b in self.bundles for p in b.pages}
        self.assertEqual(len(self.chapters), len(pages))
        self.assertEqual(len({c.output for c in self.chapters}), len(self.chapters))
        self.assertTrue(all(len(c.pages) == 1 for c in self.chapters))

    def test_written_where_the_page_word_link_points(self):
        c = self.by_page("docs/books/b02-identity/04-the-hidden-migration-surface.md")
        self.assertEqual(c.output, "docs/books/b02-identity/04-the-hidden-migration-surface.docx")
        self.assertEqual(c.path, self.site / "docs/books/b02-identity/04-the-hidden-migration-surface.docx")

    def test_title_page_names_the_chapter_and_its_book(self):
        c = self.by_page("docs/books/b02-identity/04-the-hidden-migration-surface.md")
        self.assertEqual(c.title, "Chapter 04 — The Hidden Migration Surface")
        self.assertEqual(c.subtitle, "From Book 02 — Identity & Directory, Federal Modernization Workbook")
        self.assertFalse(c.aliases)

    def test_page_titled_like_its_bundle_keeps_default_subtitle(self):
        page = bb.REPO / "docs/books/b02-identity/04-the-hidden-migration-surface.md"
        one = bb.Bundle(output="guide.docx", title="Chapter 04 — The Hidden Migration Surface", subtitle="",
                        root=page.parent, pages=[page])
        (c,) = bb.chapter_bundles([one], self.site, "Default subtitle")
        self.assertEqual(c.subtitle, "Default subtitle")

    def test_page_in_two_bundles_is_built_once_from_the_first(self):
        page = bb.REPO / "docs/books/b02-identity/04-the-hidden-migration-surface.md"
        first = bb.Bundle(output="a.docx", title="First", subtitle="", root=page.parent, pages=[page])
        second = bb.Bundle(output="b.docx", title="Second", subtitle="", root=page.parent, pages=[page])
        (c,) = bb.chapter_bundles([first, second], self.site)
        self.assertEqual(c.subtitle, "From First, Federal Modernization Workbook")


def _p(text: str, style: str = "Compact") -> str:
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr><w:r><w:t>{text}</w:t></w:r></w:p>'


def _table(rows: int, text: str = "word") -> str:
    row = "<w:tr>" + 2 * f"<w:tc>{_p(text)}</w:tc>" + "</w:tr>"
    return '<w:tbl><w:tblGrid><w:gridCol w:w="4680"/><w:gridCol w:w="4680"/></w:tblGrid>' + rows * row + "</w:tbl>"


class WordLayout(unittest.TestCase):
    def test_a_table_that_fits_keeps_every_row_but_the_last_with_the_next(self):
        out = bb.tidy_tables(_table(5))
        self.assertEqual(out.count("<w:keepNext/>"), 8)          # two cells in each of four rows
        self.assertEqual(out.count("<w:cantSplit/>"), 5)

    def test_a_long_table_may_split_but_not_at_its_first_or_last_rows(self):
        out = bb.tidy_tables(_table(60))
        self.assertEqual(out.count("<w:keepNext/>"), 6)          # rows 1, 2 and 59
        self.assertEqual(out.count("<w:cantSplit/>"), 60)

    def test_the_line_that_introduces_a_table_stays_with_it(self):
        self.assertIn("<w:keepNext/>", bb.tidy_tables(_p("as four tracks:", "BodyText") + _table(60)).split("<w:tbl>")[0])
        self.assertNotIn("<w:keepNext/>", bb.tidy_tables(_p("A sentence.", "BodyText") + _table(60)).split("<w:tbl>")[0])

    def test_every_section_gets_the_running_header(self):
        first = '<w:p><w:pPr><w:sectPr><w:pgSz w:w="15840" w:h="12240"/></w:sectPr></w:pPr></w:p>'
        last = '<w:sectPr><w:headerReference r:id="rId9" w:type="default"/></w:sectPr>'
        self.assertEqual(bb.tidy_pages(first + last).count('r:id="rId9"'), 2)

    def test_a_heading_moves_to_its_landscape_table_and_leaves_no_empty_page(self):
        def end(page: str) -> str:
            return f"<w:p><w:pPr><w:sectPr><w:pgSz {page}/></w:sectPr></w:pPr></w:p>"
        portrait, landscape = end('w:w="12240" w:h="15840"'), end('w:w="15840" w:h="12240" w:orient="landscape"')
        one = _p("Text") + _p("First", "Heading2") + portrait + _table(2) + landscape
        self.assertLess(bb.tidy_pages(one).index("12240"), bb.tidy_pages(one).index("First"))
        two = bb.tidy_pages(one + _p("Second", "Heading2") + portrait + _table(2) + landscape)
        self.assertEqual(two.count("<w:sectPr>"), 2)     # one portrait end, one landscape end
        self.assertIn("Second", two)

    def test_an_image_taller_than_the_page_is_scaled_in_proportion(self):
        inch = 914400
        drawing = (f'<w:drawing><wp:extent cx="{4 * inch}" cy="{10 * inch}"/>'
                   f'<a:ext cx="{4 * inch}" cy="{10 * inch}"/></w:drawing>')
        out = bb.tidy_pages(drawing)
        self.assertEqual(out.count(f'cx="{4 * bb.MAX_IMAGE // 10}" cy="{bb.MAX_IMAGE}"'), 2)

    def test_a_page_break_goes_on_the_next_paragraph(self):
        self.assertIn('<w:pStyle w:val="Heading2"/><w:pageBreakBefore/>', bb.break_before(_p("Next", "Heading2"), 0))

    def test_every_file_of_several_pages_gets_the_book_layout_and_chapters_do_not(self):
        bundles = bb.load_bundles(bb.RenderRules())
        for b in bundles:
            self.assertEqual((b.book, b.notes), (True, "book") if len(b.pages) > 1 else (False, "chapter"), b.output)
        self.assertIn("b01-transformation-arc-bundle.docx", {b.output for b in bundles if b.book})
        self.assertFalse(any(c.book for c in bb.chapter_bundles(bundles, Path("/site"), "")))


@unittest.skipUnless(shutil.which("quarto") or shutil.which("pandoc"), "pandoc isn't installed")
class WordFilters(unittest.TestCase):
    @staticmethod
    def run_filter(path: Path, markdown: str, **env: str) -> str:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "a.docx"
            subprocess.run([*bb.find_pandoc(), "-f", "markdown", "-o", str(out), "--lua-filter", str(path)], input=markdown,
                           capture_output=True, text=True, encoding="utf-8", check=True, env={**os.environ, **env})
            with zipfile.ZipFile(out) as z:
                return z.read("word/document.xml").decode("utf-8")

    def opening(self, lead_words: int, then: str) -> str:
        page = ("# Chapter 01 — Title\n\n*Summary.*\n\n::: {.callout-note}\n## In this chapter\n\nWhat it covers.\n:::\n\n"
                + "LEAD " + "word " * lead_words + "\n\n" + then + "\n")
        return self.run_filter(bb.FILTER, page, BUNDLE_OPENERS="page")

    def test_a_short_lead_stays_on_the_chapter_opening_page(self):
        out = self.opening(40, "## First section")
        self.assertLess(out.index("LEAD"), out.index(bb.OPENER_END))
        self.assertLess(out.index(bb.OPENER_END), out.index("First section"))

    def test_a_long_lead_starts_on_the_next_page_unless_a_figure_follows_it(self):
        out = self.opening(220, "## First section")
        self.assertLess(out.index(bb.OPENER_END), out.index("LEAD"))
        self.assertNotIn(bb.OPENER_END, self.opening(220, "![Caption](missing.png)"))

    def test_only_a_long_table_with_tall_rows_turns_sideways(self):
        def turns(rows: int, words: int) -> bool:
            page = "\n".join(["| A | B | C | D | E |", "|---|---|---|---|---|"] + rows * ["|" + " plain" * words + " |" + (" plain" * words + " |") * 4])
            return "landscape" in self.run_filter(bb.TABLES, page)
        self.assertFalse(turns(3, 30))       # short
        self.assertFalse(turns(30, 11))      # long, short rows
        self.assertTrue(turns(30, 30))       # long, tall rows


@unittest.skipIf(bb.Image is None, "Pillow isn't installed")
class SmallImages(unittest.TestCase):
    @staticmethod
    def png(image) -> bytes:
        import io
        out = io.BytesIO()
        image.save(out, "PNG", dpi=(192, 192))
        return out.getvalue()

    def test_a_diagram_gets_a_palette_and_keeps_its_size_and_resolution(self):
        import io
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (900, 600), "white")
        draw = ImageDraw.Draw(im)
        for i in range(40):
            draw.rectangle((i * 20, i * 10, i * 20 + 90, i * 10 + 70), fill=(i * 6, 90, 200 - i * 4), outline="black")
        data = self.png(im)
        small = bb.small_png(data)
        self.assertLess(len(small), len(data))
        with Image.open(io.BytesIO(small)) as got:
            self.assertEqual((got.mode, got.size), ("P", (900, 600)))
            self.assertAlmostEqual(got.info["dpi"][0], 192, delta=1)

    def test_an_image_a_palette_would_change_is_left_alone(self):
        import random
        from PIL import Image
        rng = random.Random(7)
        data = self.png(Image.frombytes("RGB", (200, 200), rng.randbytes(120000)))
        self.assertEqual(bb.small_png(data), data)

    def test_each_image_is_swapped_in_the_word_file_and_nothing_else(self):
        import tempfile
        from PIL import Image
        data = self.png(Image.linear_gradient("L").convert("RGB").resize((600, 600)))
        with tempfile.TemporaryDirectory() as tmp:
            docx, done = Path(tmp) / "a.docx", {}
            with zipfile.ZipFile(docx, "w") as z:
                z.writestr("word/document.xml", "<w/>")
                z.writestr("word/media/rId1.png", data)
            saved = bb.shrink_images(docx, done)
            with zipfile.ZipFile(docx) as z:
                self.assertEqual(z.namelist(), ["word/document.xml", "word/media/rId1.png"])
                self.assertEqual(z.read("word/document.xml"), b"<w/>")
                self.assertEqual(len(data) - len(z.read("word/media/rId1.png")), saved)
            self.assertEqual(len(done), 1)


class UniqueIds(unittest.TestCase):
    def test_a_later_page_repeating_an_explicit_id_gets_a_renamed_copy(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a, b, c = (Path(d) / n for n in ("a.md", "b.md", "c.md"))
            a.write_text("## Lab {#lab-1}\n\nSee [the lab](#lab-1).\n", encoding="utf-8")
            b.write_text("## Lab {#lab-1 .unnumbered}\n\nSee [the lab](#lab-1) and [x](#lab-10).\n", encoding="utf-8")
            c.write_text("## Other {#other}\n", encoding="utf-8")
            out = bb.unique_ids([a, b, c], "t")
            self.assertEqual(out[0], a)
            self.assertEqual(out[2], c)
            self.assertNotEqual(out[1], b)
            self.assertEqual(out[1].parent, b.parent)   # relative image paths still resolve
            self.assertEqual(out[1].read_text(encoding="utf-8"),
                             "## Lab {#lab-1-2 .unnumbered}\n\nSee [the lab](#lab-1-2) and [x](#lab-10).\n")
            self.assertIn("{#lab-1 .unnumbered}", b.read_text(encoding="utf-8"))


class WordCoverage(unittest.TestCase):
    """Every published page has a built Word file, and its Download (Word) link is current."""

    @classmethod
    def setUpClass(cls):
        cls.rules = bb.RenderRules()
        cls.bundles = bb.load_bundles(cls.rules)

    def test_every_published_page_is_bundled_or_site_only(self):
        self.assertEqual(bb.uncovered_pages(self.rules, self.bundles), [],
                         "add the page to a bundle in scripts/bundles.yml, or to site_only")

    def test_site_only_entries_match_published_pages(self):
        pages = [bb.rel(p) for p in bb.published_pages(self.rules)]
        stale = [rx.pattern for rx in bb.site_only_patterns() if not any(rx.match(p) for p in pages)]
        self.assertEqual(stale, [], "site_only in scripts/bundles.yml names a page the site no longer publishes")

    def test_word_index_is_current(self):
        current = bb.WORD_INDEX.read_text(encoding="utf-8") if bb.WORD_INDEX.exists() else ""
        self.assertEqual(current, bb.word_index(self.bundles), "run: python scripts/build_bundles.py --word-index")

    def test_word_index_links_the_chapter_file_and_its_edition(self):
        import json
        index = json.loads(bb.word_index(self.bundles))
        self.assertEqual(index["docs/training/non-person-identity/index.md"],
                         {"page": "index.docx", "bundle": "training-non-person-identity-bundle.docx",
                          "title": "Learning path: Non-Person Identity in Microsoft Entra ID"})
        # A one-page edition is the chapter file, so only the page link shows.
        self.assertEqual(index["docs/books/guides/service-account-migration.md"],
                         {"page": "service-account-migration.docx"})
        self.assertNotIn("docs/downloads.md", index)


if __name__ == "__main__":
    unittest.main()
