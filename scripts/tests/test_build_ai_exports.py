"""Tests for scripts/build_ai_exports.py: the llms.txt index, page Markdown and knowledge pack.

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build_ai_exports as ex  # noqa: E402

BASE = "https://example.test/fmw/"


class Links(unittest.TestCase):
    def test_relative_page_link_becomes_site_address(self):
        out = ex.absolute_links("See [Chapter 02](02-x.md#gate).", "docs/books/b07-pki/03-y.md", BASE)
        self.assertEqual(out, f"See [Chapter 02]({BASE}docs/books/b07-pki/02-x.html#gate).")

    def test_parent_folders_and_images(self):
        out = ex.absolute_links("![d](../../images/a.svg)", "docs/books/b07-pki/03-y.md", BASE)
        self.assertEqual(out, f"![d]({BASE}docs/images/a.svg)")

    def test_absolute_and_anchor_links_unchanged(self):
        text = "[a](https://learn.microsoft.com/x) [b](#notes) [c](mailto:x@example.test)"
        self.assertEqual(ex.absolute_links(text, "docs/x.md", BASE), text)

    def test_qmd_link(self):
        self.assertEqual(ex.absolute_links("[m](../workbook-map.qmd)", "docs/start-here.md", BASE),
                         f"[m]({BASE}workbook-map.html)")


class Cleaning(unittest.TestCase):
    def test_comments_and_shortcodes_removed(self):
        body = "Text <!-- claims-ok: quoted -->here.\n\n{{< fmw-video b07 >}}\n\nEnd."
        out = ex.clean_body(body, "docs/x.md", BASE)
        self.assertNotIn("claims-ok", out)
        self.assertNotIn("{{<", out)
        self.assertIn("Text here.", out)

    def test_page_heading_comes_first_then_address(self):
        p = ex.Page("docs/x.md", "docs/x.html", "X", "About X.", body="# X\n\nBody.\n")
        out = ex.page_markdown(p, BASE)
        self.assertTrue(out.startswith("# X\n\nSource: " + BASE + "docs/x.html"))
        self.assertEqual(out.count("# X"), 1)
        self.assertIn("> About X.", out)

    def test_title_added_when_page_has_none(self):
        p = ex.Page("docs/x.md", "docs/x.html", "X", "", body="Body.\n")
        self.assertTrue(ex.page_markdown(p, BASE).startswith("# X\n\nSource: "))

    def test_short_cuts_at_a_word(self):
        self.assertEqual(ex.short("one two three", 9), "one two…")
        self.assertEqual(ex.short("short"), "short")


class Areas(unittest.TestCase):
    def test_area_keys(self):
        self.assertEqual(ex.area_of("docs/books/b07-pki/03-y.md")[0], "b07-pki")
        self.assertEqual(ex.area_of("docs/books/guides/x.md")[0], "guides")
        self.assertEqual(ex.area_of("docs/project-plans/developer-workbooks/privileged-access/01.md")[0],
                         "workbook-privileged-access")
        self.assertEqual(ex.area_of("docs/project-plans/developer-workbooks/index.md")[0], "project-plans")
        self.assertEqual(ex.area_of("index.qmd")[0], "start")
        self.assertEqual(ex.area_of("docs/about/license.md")[0], "about")

    def test_area_title_is_top_index(self):
        top = ex.Page("docs/project-plans/index.md", "docs/project-plans/index.html", "Project plans", "")
        sub = ex.Page("docs/project-plans/developer-workbooks/index.md",
                      "docs/project-plans/developer-workbooks/index.html", "Developer Workbooks", "")
        [area] = ex.build_areas([sub, top])
        self.assertEqual(area.title, "Project plans")
        self.assertIs(area.pages[0], top)


class Build(unittest.TestCase):
    """End to end on a stand-in site holding three real pages."""

    PAGES = ["index.qmd", "docs/downloads.md", "docs/books/b07-pki/index.md"]

    def test_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            for src in self.PAGES + ["404.qmd"]:
                html = site / (src.rsplit(".", 1)[0] + ".html")
                html.parent.mkdir(parents=True, exist_ok=True)
                html.write_text("<html></html>", encoding="utf-8")
            (site / "site_libs").mkdir()
            (site / "site_libs/x.html").write_text("", encoding="utf-8")
            stats = ex.build(site, site)
            self.assertEqual(stats["pages"], 3)                       # 404 and site_libs skipped
            index = (site / "llms.txt").read_text(encoding="utf-8")
            self.assertTrue(index.startswith("# Federal Modernization Workbook\n\n> "))
            self.assertIn("## Full text", index)
            self.assertIn("docs/books/b07-pki/index.md)", index)
            page = (site / "docs/books/b07-pki/index.md").read_text(encoding="utf-8")
            self.assertIn("Source: ", page)
            self.assertTrue((site / "llms-full/b07-pki.md").is_file())
            with zipfile.ZipFile(site / "downloads" / ex.PACK_NAME) as z:
                names = set(z.namelist())
            self.assertIn("fmw-knowledge-pack/README.txt", names)
            self.assertIn("fmw-knowledge-pack/llms.txt", names)
            self.assertIn("fmw-knowledge-pack/full/b07-pki.txt", names)

    def test_ai_guide_first_and_in_the_pack(self):
        # The AI guide page (its text is AI-GUIDE.md, included from the root) is named before
        # the full-text list in llms.txt, its Markdown copy has the guide's text, and the pack
        # carries AI-GUIDE.md.
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            for src in ["index.qmd", ex.GUIDE]:
                (site / (src.rsplit(".", 1)[0] + ".html")).write_text("<html></html>", encoding="utf-8")
            ex.build(site, site)
            index = (site / "llms.txt").read_text(encoding="utf-8")
            guide_md = ex.GUIDE.rsplit(".", 1)[0] + ".md"
            self.assertIn("Read first: [", index)
            self.assertLess(index.index("Read first:"), index.index("## Full text"))
            self.assertIn(guide_md, index.split("## Full text")[0])
            page = (site / guide_md).read_text(encoding="utf-8")
            self.assertIn("## 1. The FMW reasoning model", page)
            self.assertNotIn("{{<", page)
            with zipfile.ZipFile(site / "downloads" / ex.PACK_NAME) as z:
                self.assertIn(f"fmw-knowledge-pack/{ex.GUIDE_FILE}", z.namelist())
                readme = z.read("fmw-knowledge-pack/README.txt").decode("utf-8")
            self.assertIn(ex.GUIDE_FILE, readme)

    def test_home_page_and_forwarding_pages(self):
        # The home page at the root comes from docs/new-look/index.md (scripts/newlook/postrender.py);
        # pages that only forward (redirects, the old home address) get no Markdown copy.
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "docs/new-look").mkdir(parents=True)
            (site / "index.html").write_text("<html></html>", encoding="utf-8")
            (site / "docs/new-look/index.html").write_text(
                '<html><head><meta http-equiv="refresh" content="0; url=../../index.html"></head></html>',
                encoding="utf-8")
            pages = {p.html: p.source for p in ex.published_pages(site)}
            self.assertEqual(pages, {"index.html": "docs/new-look/index.md"})


def page(source: str, title: str = "") -> "ex.Page":
    return ex.Page(source, source.rsplit(".", 1)[0] + ".html", title or source, "")


class Parts(unittest.TestCase):
    """An area larger than the limit is split between units, into the fewest parts."""

    def area(self, sources: list[str], key: str = "training") -> "ex.Area":
        return ex.Area(key, "Training paths", (4,), [page(s) for s in sources])

    def test_small_area_is_one_part(self):
        a = self.area(["docs/training/index.md", "docs/training/labs.md"])
        plan = ex.plan_parts(a, {p.source: 10 for p in a.pages}, limit=100)
        self.assertEqual(len(plan), 1)

    def test_folders_with_a_landing_page_stay_together(self):
        a = self.area(["docs/training/index.md",
                       "docs/training/pki/index.md", "docs/training/pki/01-a.md", "docs/training/pki/02-b.md",
                       "docs/training/ddi/index.md", "docs/training/ddi/01-a.md"])
        units = ex.units_of(a, {p.source: 10 for p in a.pages}, limit=100)
        self.assertEqual([len(ps) for _, ps in units], [1, 3, 2])
        self.assertEqual(units[1][0], "docs/training/pki/index.md")    # named by its landing page

    def test_folder_without_a_landing_page_or_over_the_limit_is_split_into_pages(self):
        a = self.area(["docs/about/a.md", "docs/about/b.md", "docs/topics/index.md", "docs/topics/x.md"], "about")
        units = ex.units_of(a, {p.source: 10 for p in a.pages}, limit=100)
        self.assertEqual([len(ps) for _, ps in units], [1, 1, 2])
        units = ex.units_of(a, {p.source: 60 for p in a.pages}, limit=100)
        self.assertEqual([len(ps) for _, ps in units], [1, 1, 1, 1])

    def test_fewest_parts_each_within_the_limit_in_order(self):
        sources = [f"docs/books/b02-identity/{i:02d}-c.md" for i in range(1, 9)]
        a = self.area(sources, "b02-identity")
        sizes = dict(zip(sources, [40, 40, 20, 50, 50, 30, 30, 40]))
        plan = ex.plan_parts(a, sizes, limit=100)
        # 300 in all: 40+40+20, 50+50, 30+30+40 is the only way into three.
        self.assertEqual([len(part) for part in plan], [3, 2, 3])
        self.assertEqual([p.source for part in plan for _, ps in part for p in ps], sources)
        for part in plan:
            self.assertLessEqual(sum(sizes[p.source] for _, ps in part for p in ps), 100)

    def test_a_page_over_the_limit_is_a_part_by_itself(self):
        sources = ["docs/reference/a.md", "docs/reference/b.md", "docs/reference/c.md"]
        plan = ex.plan_parts(self.area(sources, "reference"), dict(zip(sources, [20, 250, 20])), limit=100)
        self.assertEqual([[p.source for _, ps in part for p in ps] for part in plan],
                         [[sources[0]], [sources[1]], [sources[2]]])

    @staticmethod
    def stand_in(site: Path, sources: list[str]) -> None:
        for src in sources:
            html = site / (src[:-3] + ".html")
            html.parent.mkdir(parents=True, exist_ok=True)
            html.write_text("<html></html>", encoding="utf-8")

    def test_build_writes_parts_an_index_at_the_area_address_and_pack_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            sources = sorted(p.relative_to(ex.REPO).as_posix()
                             for p in (ex.REPO / "docs/books/guides").glob("*.md"))[:4]
            self.stand_in(site, sources)
            stats = ex.build(site, site, max_tokens=8_000)
            self.assertGreater(stats["files"], stats["areas"])
            full = site / "llms-full"
            parts = sorted(full.glob("guides-*.md"))
            self.assertGreater(len(parts), 1)
            index = (full / "guides.md").read_text(encoding="utf-8")
            self.assertIn(f"in {len(parts)} parts", index)
            self.assertIn("llms-full/guides-1.md", index)
            # Every page is in exactly one part, each headed by its address.
            text = "".join(p.read_text(encoding="utf-8") for p in parts)
            for src in sources:
                self.assertEqual(text.count(f"Source: {ex.site_url()}{src[:-3]}.html\n"), 1, src)
            llms = (site / "llms.txt").read_text(encoding="utf-8")
            self.assertIn(f"pages in {len(parts)} parts", llms)
            self.assertIn(f"  - [Part 1 of {len(parts)}](", llms)
            with zipfile.ZipFile(site / "downloads" / ex.PACK_NAME) as z:
                names = set(z.namelist())
                readme = z.read("fmw-knowledge-pack/README.txt").decode("utf-8")
            self.assertIn("fmw-knowledge-pack/full/guides-1.txt", names)
            self.assertNotIn("fmw-knowledge-pack/full/guides.txt", names)
            self.assertIn("full/guides-1.txt", readme)

    def test_a_book_is_one_file_whatever_its_size(self):
        self.assertTrue(ex.is_book("b02-identity"))
        self.assertFalse(ex.is_book("guides"))
        self.assertFalse(ex.is_book("workbook-privileged-access"))
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            sources = ["docs/books/b07-pki/index.md"] + sorted(
                p.relative_to(ex.REPO).as_posix() for p in (ex.REPO / "docs/books/b07-pki").glob("0[1-3]-*.md"))
            self.stand_in(site, sources)
            stats = ex.build(site, site, max_tokens=8_000)
            self.assertEqual(stats["files"], stats["areas"])
            self.assertEqual(list((site / "llms-full").glob("b07-pki-*.md")), [])
            text = (site / "llms-full/b07-pki.md").read_text(encoding="utf-8")
            for src in sources:
                self.assertIn(f"Source: {ex.site_url()}{src[:-3]}.html\n", text)

if __name__ == "__main__":
    unittest.main()
