"""Tests for the site's build: scripts/newlook/render.py, postrender.py, assemble.py,
build_context.py and verify_learn.py.

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "newlook"))

import assemble  # noqa: E402
import build_context as bctx  # noqa: E402
import postrender  # noqa: E402
import render  # noqa: E402
import verify_learn  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


class Compose(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.base = yaml.safe_load((REPO / "_quarto.yml").read_text(encoding="utf-8"))
        cls.cfg = render.compose(REPO)

    def test_current_site_config_is_untouched(self) -> None:
        again = yaml.safe_load((REPO / "_quarto.yml").read_text(encoding="utf-8"))
        self.assertEqual(again, self.base)
        self.assertNotIn("newlook", (REPO / "_quarto.yml").read_text(encoding="utf-8").lower())

    def test_navbar_is_replaced_not_appended(self) -> None:
        left = self.cfg["website"]["navbar"]["left"]
        texts = [i.get("text") for i in left]
        # Dec 1, 2026: the catalog moved onto the home page ("Catalog replaces Topics"), so the
        # navbar has no Browse item: Home is the catalog.
        self.assertEqual(texts[:4], ["Home", "Topics", "Plans", "Tasks"])
        self.assertNotIn("Browse", texts)
        self.assertEqual(len(texts), len(set(texts)))
        self.assertNotIn("Projects", texts)

    def test_topics_menu_is_the_current_sites(self) -> None:
        current = next(i["menu"] for i in self.base["website"]["navbar"]["left"] if i.get("text") == "Topics")
        menus = {i["text"]: i.get("menu", []) for i in self.cfg["website"]["navbar"]["left"]}
        self.assertEqual(menus["Topics"], current)

    def test_new_paths_and_workbooks_appear_by_folder(self) -> None:
        menus = {i["text"]: i.get("menu", []) for i in self.cfg["website"]["navbar"]["left"]}
        paths = {m.get("href") for m in menus["Learning paths"]}
        for index in REPO.glob("docs/training/*/index.md"):
            if not index.parent.name.startswith("_"):
                self.assertIn(index.relative_to(REPO).as_posix(), paths)
        workbooks = {m.get("href") for m in menus["Workbooks"]}
        for index in REPO.glob("docs/project-plans/developer-workbooks/*/index.md"):
            self.assertIn(index.relative_to(REPO).as_posix(), workbooks)

    def test_lists_are_extended(self) -> None:
        proj = self.cfg["project"]
        self.assertEqual(proj["output-dir"], "_site-newlook")
        self.assertNotIn("index.qmd", proj["render"])
        self.assertIn("docs/new-look/**/*.md", proj["render"])
        for script in self.base["project"]["pre-render"]:
            self.assertIn(script, proj["pre-render"])
        self.assertIn("scripts/newlook/build_context.py", proj["pre-render"])
        html = self.cfg["format"]["html"]
        self.assertEqual(html["filters"][-1], "newlook/newlook.lua")
        self.assertEqual(list(self.cfg["format"]), ["html"])
        self.assertEqual(len(self.cfg["website"]["sidebar"]), len(self.base["website"]["sidebar"]))

    def test_books_get_their_word_edition(self) -> None:
        text = yaml.safe_dump(self.cfg["website"]["sidebar"])
        self.assertIn("downloads/b02-identity-bundle.docx", text)


class Primary(unittest.TestCase):
    """The design is the site's main build: at the root, without the preview's extras."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg = render.compose(REPO)

    def test_published_at_the_root(self) -> None:
        web = self.cfg["website"]
        self.assertEqual(web["site-url"], "https://whalermike.github.io/modernization-workbook/")
        self.assertNotIn("preview", web["title"].lower())
        self.assertFalse((REPO / "newlook/preview-banner.html").exists())
        self.assertNotIn("preview-banner", yaml.safe_dump(self.cfg["format"]["html"]))

    def test_no_copy_link_buttons(self) -> None:
        self.assertNotIn("assets/copy-link.html", yaml.safe_dump(self.cfg["format"]["html"]))

    def test_footer_links_about_not_the_archived_design(self) -> None:
        right = self.cfg["website"]["page-footer"]["right"]
        hrefs = [i.get("href") for i in right]
        self.assertIn("docs/new-look/about.md", hrefs)
        self.assertFalse(any("/classic" in str(h) for h in hrefs), hrefs)

    def test_later_renders_can_skip_the_design_prerender(self) -> None:
        pre = self.cfg["project"]["pre-render"]
        self.assertIn("scripts/newlook/build_context.py", pre)
        again = render.compose(REPO, design_prerender=False)["project"]["pre-render"]
        self.assertNotIn("scripts/newlook/build_context.py", again)
        self.assertNotIn("scripts/build_catalog.py", again)
        self.assertIn("scripts/command_reference.py", again)

    def test_archived_design_is_not_built(self) -> None:
        # WD-190: the previous design's profile and banner are gone; the deploy renders one design.
        self.assertFalse((REPO / "_quarto-classic.yml").exists())
        self.assertFalse((REPO / "assets/classic-banner.html").exists())
        flow = (REPO / ".github/workflows/quarto-pages.yml").read_text(encoding="utf-8")
        self.assertNotIn("--profile", flow)
        self.assertIn("scripts/newlook/render.py", flow)
        self.assertIn("--chapters _downloads", flow)
        self.assertIn("build_ai_exports.py --site _site-newlook", flow)
        self.assertIn("--baseline data/site-addresses.txt", flow)

    def test_baseline_is_committed(self) -> None:
        lines = assemble.read_baseline(REPO / "data/site-addresses.txt")
        self.assertEqual(lines, sorted(set(lines)))
        for must in ("index.html", "404.html", "sitemap.xml", "llms.txt", "downloads/start-kit.zip",
                     "pagefind/pagefind.js"):
            self.assertIn(must, lines)
        self.assertFalse([l for l in lines if assemble.index_piece(l)])
        self.assertFalse([a for a in lines if assemble.hashed_lib(a)])

    def test_published_book_diagrams_are_site_resources(self) -> None:
        prefix = "docs/images/diagrams/b01-transformation-arc/svg/"
        baseline = [p for p in assemble.read_baseline(REPO / "data/site-addresses.txt")
                    if p.startswith(prefix) and p.endswith(".svg")]
        self.assertTrue(baseline)
        resources = {p.relative_to(REPO).as_posix()
                     for pattern in self.cfg["project"]["resources"] for p in REPO.glob(pattern) if p.is_file()}
        self.assertFalse(set(baseline) - resources)

    def test_hashed_search_files_are_index_pieces(self) -> None:
        # The deploy for #929 failed on pagefind.en_<hash>.pf_meta: its name changes every build.
        self.assertTrue(assemble.index_piece("pagefind/pagefind.en_98f66a3546.pf_meta"))
        self.assertTrue(assemble.index_piece("pagefind/fragment/en_1a2b.pf_fragment"))
        for kept in ("pagefind/pagefind.js", "pagefind/pagefind-entry.json", "pagefind/wasm.en.pagefind"):
            self.assertFalse(assemble.index_piece(kept))

    def test_hashed_style_files(self) -> None:
        # The deploys after #940 failed on bootstrap-<hash>.min.css: a style change renames it.
        h = "4fd98c00bff9c14c928ceeb310369137"
        self.assertEqual(assemble.hashed_lib(f"site_libs/bootstrap/bootstrap-{h}.min.css"),
                         "site_libs/bootstrap/bootstrap.min.css")
        self.assertEqual(assemble.hashed_lib(f"classic/site_libs/quarto-html/quarto-syntax-highlighting-{h}.css"),
                         "classic/site_libs/quarto-html/quarto-syntax-highlighting.css")
        for kept in ("site_libs/bootstrap/bootstrap.min.js", "site_libs/bootstrap/bootstrap-icons.css",
                     f"docs/books/bootstrap-{h}.min.css"):
            self.assertIsNone(assemble.hashed_lib(kept))

    def test_home_page_is_clean(self) -> None:
        text = (REPO / "docs/new-look/index.md").read_text(encoding="utf-8")
        for gone in ("research-status", "review-status", "what-differs", "What differs", 'nl-types"', "nl-chips", "Copy link"):
            self.assertNotIn(gone, text)
        # Nov 30, 2026: the owner chose "Straight to Topics": no search box or start cards above
        # the topics (search stays in the top menu).
        for gone in ("nl-hero-search", "nl-start", "I have a problem"):
            self.assertNotIn(gone, text)
        # Dec 1, 2026: "Catalog replaces Topics": the intro, then the catalog (sorted by the plan),
        # then Start with these, Roles, Learning paths and More. The Topics tiles left the home
        # page (they stay in the Topics menu and on the Topics page); #topics lands on the catalog.
        self.assertNotIn("## Topics", text)
        self.assertNotIn("_topics.md", text)
        self.assertFalse((REPO / "docs/new-look/_topics.md").exists())
        self.assertFalse((REPO / "docs/new-look/browse.md").exists())
        order = [text.index(s) for s in ("**Why governance.**", 'id="topics"', "## Browse the workbook {#browse}",
                                         'id="nl-browse"', "## Start with these", "## Roles", "## Learning paths",
                                         "## More ways in")]
        self.assertEqual(order, sorted(order))
        self.assertIn('<option value="plan">', text[text.index('id="nl-sort"'):])
        self.assertLess(text.index('<option value="plan">'), text.index('<option value="relevance">'))
        self.assertIn('<script src="new-look.js" defer></script>', text)
        self.assertNotIn('href="browse.html', text)

    def test_three_or_four_featured_paths(self) -> None:
        site = bctx.Site(REPO)
        featured = [i for i in site.catalog["items"] if i["type"] == "Learning path" and i["featured"]]
        self.assertIn(len(featured), (3, 4))
        paths = sum(1 for i in site.catalog["items"] if i["type"] == "Learning path")
        self.assertIn(f"All {paths} learning paths", bctx.path_cards(site))

    def test_the_catalog_shows_each_gate(self) -> None:
        """The gates the Topics tiles showed (topic-order.yml) are in the catalog's plan, with their pages."""
        order = yaml.safe_load((REPO / "data/newlook/topic-order.yml").read_text(encoding="utf-8"))
        hubs = {t["id"]: t["title"] for t in yaml.safe_load((REPO / "data/topics.yml").read_text(encoding="utf-8"))["topics"]}
        catalog = bctx.Site(REPO).catalog
        shown = {k: v for g in catalog["topic_groups"] for k, v in (g.get("gates") or {}).items()}
        wanted = {hubs[i]: gate for g in order["groups"] for i, gate in (g.get("gates") or {}).items()}
        self.assertTrue(wanted)
        self.assertEqual(sorted(shown), sorted(wanted))
        for title, gate in wanted.items():
            self.assertEqual(shown[title]["text"], gate["text"])
            self.assertTrue((REPO / gate["page"].split("#")[0]).is_file(), gate["page"])

    def test_home_links_to_its_catalog_not_browse(self) -> None:
        site = bctx.Site(REPO)
        parts = bctx.role_tiles(site) + bctx.start_cards(site) + bctx.path_cards(site) + bctx.home_more(site)
        self.assertNotIn("browse.html", parts)
        self.assertIn('href="index.html?includes=Learning+path#browse"', parts)
        self.assertIn('href="index.html?tier=Foundational&amp;tier=Recommended#browse"', parts)
        self.assertEqual(bctx.catalog(), "index.html#browse")

    def test_a_role_without_paths_gets_its_start_links(self) -> None:
        tiles = bctx.role_tiles(bctx.Site(REPO))
        self.assertNotIn("0 learning paths", tiles)
        self.assertIn("../start-here.html", tiles)


class PostRender(unittest.TestCase):
    def test_rebase_to_the_root(self) -> None:
        page = ('<meta name="quarto:offset" content="../../"><a href="browse.html?type=Book">b</a> '
                '<form action="search.html"></form> <script src="../../site_libs/x.js"></script> '
                '<a href="../topics/pki.html#gates">t</a> <a href="#topics">here</a> <a href="https://example.org/a">e</a>')
        new = postrender.rebase(page, "docs/new-look")
        self.assertIn('content="./"', new)
        self.assertIn('href="docs/new-look/browse.html?type=Book"', new)
        self.assertIn('action="docs/new-look/search.html"', new)
        self.assertIn('src="site_libs/x.js"', new)
        self.assertIn('href="docs/topics/pki.html#gates"', new)
        self.assertIn('href="#topics"', new)
        self.assertIn('href="https://example.org/a"', new)

    def test_publish_home_and_forward(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "docs/new-look").mkdir(parents=True)
            (out / "docs/new-look/index.html").write_text('<a href="browse.html">b</a>', encoding="utf-8")
            (out / "docs/books").mkdir(parents=True)
            (out / "docs/books/a.html").write_text('<a href="../new-look/index.html#paths">home</a> '
                                                    '<a href="../../downloads/kit.zip">zip</a>', encoding="utf-8")
            self.assertEqual(postrender.main(["--out", str(out)]), 0)
            self.assertIn('href="docs/new-look/browse.html"', (out / "index.html").read_text(encoding="utf-8"))
            # The catalog's old page forwards to the home page's catalog, keeping the filters.
            fwd = (out / "docs/new-look/browse.html").read_text(encoding="utf-8")
            self.assertIn('content="0; url=../../index.html#browse"', fwd)
            self.assertIn("'../../index.html' + window.location.search + (window.location.hash || '#browse')", fwd)
            self.assertIn(postrender.STUB_MARK, fwd)
            stub = (out / "docs/new-look/index.html").read_text(encoding="utf-8")
            self.assertIn("../../index.html", stub)
            page = (out / "docs/books/a.html").read_text(encoding="utf-8")
            self.assertIn('href="../../index.html#paths"', page)
            # Downloads stay relative: the assembled site has them at the root.
            self.assertIn('href="../../downloads/kit.zip"', page)
            # A second run doesn't publish the forwarding page as the home page.
            postrender.main(["--out", str(out)])
            self.assertIn("browse.html", (out / "index.html").read_text(encoding="utf-8"))


class Assemble(unittest.TestCase):
    def build(self, root: Path, files: dict[str, str]) -> None:
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")

    BASELINE = ["index.html", "docs/books/a.html", "docs/books/a.md", "docs/books/a.docx", "downloads/kit.zip",
                "downloads/Book_01.docx", "llms.txt", "old.html", "pagefind/pagefind.js", "pagefind/fragment/old.pf",
                "classic/index.html", "classic/docs/books/a.html", "classic/site_libs/s.css",
                "classic/pagefind/fragment/x.pf", "new-look/index.html", "new-look/docs/new-look/browse.html"]

    def sites(self, tmp: Path) -> tuple[Path, Path, Path]:
        site, downloads, out = tmp / "site", tmp / "downloads", tmp / "out"
        self.build(site, {
            "index.html": "home", "docs/books/a.html": "a", "docs/books/a.md": "a as Markdown",
            "docs/new-look/index.html": '<meta http-equiv="refresh" content="0; url=../../index.html">',
            "docs/new-look/browse.html": "browse", "llms.txt": "llms", "downloads/fmw-knowledge-pack.zip": "zip",
            "old.html": '<meta http-equiv="refresh" content="0; url=docs/books/a.html">',
            "pagefind/pagefind.js": "js", "pagefind/fragment/new.pf": "new",
        })
        self.build(downloads, {"docs/books/a.docx": "docx", "downloads/kit.zip": "zip",
                               "downloads/Book_01.docx": "docx", "llms.txt": "not this one"})
        return site, downloads, out

    def test_assemble_keeps_every_address(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site, downloads, out = self.sites(Path(tmp))
            result = assemble.assemble(site, downloads, out, self.BASELINE)
            d = assemble.check(self.BASELINE, out)
            self.assertTrue(d["ok"], d)
            for rel in ("docs/books/a.docx", "downloads/kit.zip", "downloads/Book_01.docx", "llms.txt"):
                self.assertTrue((out / rel).exists(), rel)
            # Where both builds have a file, the site's copy is kept.
            self.assertEqual((out / "llms.txt").read_text(encoding="utf-8"), "llms")
            self.assertEqual(result["in_both"], ["llms.txt"])
            # classic/ and new-look/: every page forwards to the same page at the root.
            fwd = (out / "classic/docs/books/a.html").read_text(encoding="utf-8")
            self.assertIn("../../../docs/books/a.html", fwd)
            self.assertIn("index.html", (out / "classic/index.html").read_text(encoding="utf-8"))
            self.assertIn("../../../index.html", (out / "new-look/docs/new-look/index.html").read_text(encoding="utf-8"))
            self.assertTrue((out / "new-look/docs/new-look/browse.html").exists())
            # The old layouts' styles and search index go; so do the old index's hashed pieces.
            self.assertEqual(d["support_dropped"], ["classic/site_libs/s.css"])
            self.assertEqual(sorted(d["index_replaced"]), ["classic/pagefind/fragment/x.pf", "pagefind/fragment/old.pf"])
            self.assertIn("downloads/fmw-knowledge-pack.zip", d["new"])

    def test_a_renamed_style_file_passes_only_with_its_replacement(self) -> None:
        old, new = "site_libs/bootstrap/bootstrap-" + "a" * 32 + ".min.css", "site_libs/bootstrap/bootstrap-" + "b" * 32 + ".min.css"
        with tempfile.TemporaryDirectory() as tmp:
            site, downloads, out = self.sites(Path(tmp))
            self.build(site, {new: "css"})
            assemble.assemble(site, downloads, out, self.BASELINE + [old])
            d = assemble.check(self.BASELINE + [old], out)
            self.assertTrue(d["ok"], d)
            self.assertEqual(d["lib_replaced"], [old])
            self.assertNotIn(new, d["new"])
            (out / new).unlink()
            d = assemble.check(self.BASELINE + [old], out)
            self.assertFalse(d["ok"])
            self.assertEqual(d["lost"], [old])

    def test_a_lost_address_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site, downloads, out = self.sites(Path(tmp))
            (downloads / "downloads/kit.zip").unlink()
            assemble.assemble(site, downloads, out, self.BASELINE)
            d = assemble.check(self.BASELINE, out)
            self.assertFalse(d["ok"])
            self.assertEqual(d["lost"], ["downloads/kit.zip"])

    def test_a_forward_with_no_target_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site, downloads, out = self.sites(Path(tmp))
            (site / "gone.html").write_text('<meta http-equiv="refresh" content="0; url=docs/nothing.html">',
                                            encoding="utf-8")
            assemble.assemble(site, downloads, out, self.BASELINE)
            d = assemble.check(self.BASELINE, out)
            self.assertFalse(d["ok"])
            self.assertIn("gone.html -> docs/nothing.html", d["dangling"])

    def test_baseline_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            site, downloads, out = self.sites(tmp)
            base = tmp / "addresses.txt"
            code = assemble.main(["--site", str(site), "--downloads", str(downloads), "--out", str(out),
                                  "--baseline", str(base), "--write-baseline"])
            self.assertEqual(code, 0)
            lines = assemble.read_baseline(base)
            self.assertIn("classic/docs/books/a.html", lines)
            self.assertNotIn("pagefind/fragment/new.pf", lines)
            self.assertEqual(assemble.main(["--site", str(site), "--downloads", str(downloads), "--out", str(out),
                                            "--baseline", str(base)]), 0)


class Context(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = bctx.Site(REPO)

    def test_helpers(self) -> None:
        self.assertEqual(bctx.auto_id("GCC availability, by feature"), "gcc-availability-by-feature")
        self.assertEqual(bctx.href("docs/books/b02-identity/01-a.md", "docs/training/labs.md#hr"), "../../training/labs.html#hr")
        self.assertEqual(bctx.href("docs/x/a.md", "docs/x/b.md", ext=".md"), "b.md")
        self.assertEqual(bctx.duration(125), "2 hr 5 min")

    def test_generated_pages_are_current(self) -> None:
        for path, text in bctx.generated(self.site).items():
            self.assertEqual((REPO / path).read_text(encoding="utf-8"), text,
                             f"{path} is out of date: run python scripts/newlook/build_context.py")

    def test_every_plan_item_is_in_the_catalog(self) -> None:
        for plan in self.site.data["reading-plans"]["plans"]:
            for ms in plan["milestones"]:
                for ident in ms["items"]:
                    self.assertIn(ident, self.site.items, f"reading plan {plan['slug']}: {ident} isn't in the catalog")

    def test_common_tasks_page(self) -> None:
        """Phase 2's ways in: its own page (not the home page), linked from the navbar and More ways in."""
        page = bctx.tasks_page(self.site)
        data = self.site.data["tasks"]
        for t in data["tasks"]:
            self.assertIn(f"{{#{t['id']}}}", page)
            for step in t["steps"]:
                self.assertTrue(step["links"], t["id"])
        self.assertEqual(page.count('class="nl-door-ask"'), len(data["doors"]))
        # A link with a query names the .html page: Quarto doesn't rewrite page.md?query.
        self.assertNotRegex(page, r"\.md\?")
        self.assertIn("(index.html?type=Book#browse)", page)
        self.assertNotIn("browse.html", page)
        self.assertNotIn("browse.md", page)
        self.assertIn('<a href="tasks.html">Common tasks</a>', bctx.home_more(self.site))
        self.assertNotIn("tasks", (REPO / "docs/new-look/index.md").read_text(encoding="utf-8"))

    def test_common_tasks_links_must_resolve(self) -> None:
        good = self.site.data["tasks"]
        for bad in ({"link": "docs/books/no-such-page.md"}, {"link": "docs/start-here.md#no-such-anchor"},
                    {"link": "#no-such-task"}, {"link": "downloads/no-such.zip", "label": "x"}):
            self.site.data["tasks"] = {"tasks": [{"id": "t", "title": "T", "for": "x",
                                                  "steps": [{"text": "s", "links": [bad]}]}]}
            try:
                with self.assertRaises(SystemExit, msg=bad):
                    bctx.tasks_page(self.site)
            finally:
                self.site.data["tasks"] = good

    def test_every_page_asks_for_feedback_and_nothing_else(self) -> None:
        """Phase 4: one link to the page-feedback form at the foot of every page; no tracking."""
        for p in ("docs/books/guides/one-page-ask.md", "docs/new-look/index.md", "docs/training/pki/index.md"):
            bottom = self.site.context(p)["bottom"]
            self.assertIn("template=page-feedback.yml", bottom)
            self.assertIn("page=" + bctx.urllib.parse.quote(bctx.page_url(p), safe=""), bottom)
        self.assertIn("Page+feedback%3A+home+page", bctx.feedback_link("docs/new-look/index.md"))
        search = (REPO / "docs/new-look/search.md").read_text(encoding="utf-8")
        self.assertIn('id="nl-s-feedback"', search)
        for f in (REPO / "_quarto.yml", REPO / "newlook/_quarto-newlook.yml"):
            text = f.read_text(encoding="utf-8").lower()
            for tracker in ("google-analytics", "googletagmanager", "plausible", "goatcounter", "cookie-consent"):
                self.assertNotIn(tracker, text)

    def test_findings_page_routes_every_rule_and_family(self) -> None:
        """Phase 3: every Start Kit rule and Zero Trust finding family is on the page, with a fix."""
        import json
        page = bctx.findings_page(self.site)
        routes = json.loads((REPO / bctx.START_KIT_ROUTES).read_text(encoding="utf-8"))["routes"]
        families = json.loads((REPO / bctx.ZTA_FAMILIES).read_text(encoding="utf-8"))["families"]
        for rule in routes:
            self.assertIn(f"| `{rule}` |", page)
        for f in families.values():
            self.assertIn(f"| {f['title']} |", page)
        self.assertEqual(page.count("*(nearest page)*"), sum(1 for r in routes.values() if r["confidence"] == "low"))
        self.assertIn("(findings.md#start-kit)", bctx.tasks_page(self.site))
        self.assertIn('<a href="findings.html">From findings to action</a>', bctx.home_more(self.site))

    def test_next_in_this_task(self) -> None:
        """A page in a Common tasks sequence links the next page of that task; the last links nothing."""
        rows = self.site.task_next("docs/books/guides/one-page-ask.md")
        self.assertEqual([(k, t) for k, _, t in rows], [("Next in this task", "docs/books/guides/charter-sign-off-sheet.md")])
        self.assertIn("Next in this task", self.site.related("docs/books/guides/one-page-ask.md"))
        self.assertEqual(self.site.task_next("docs/books/b00-orientation/10-retirement-steady-state-and-success.md"), [])

    def test_labels_are_from_the_short_list(self) -> None:
        cfg = self.site.data["doc-types"]
        allowed = {label for _, label in cfg["rules"]} | set(cfg["doc-types"].values()) | {cfg["fallback"]}
        scoped = {label for labels in cfg["scopes"].values() for label in labels}
        self.assertLessEqual(allowed, scoped, "every label needs a search scope")
        for p in self.site.pages:
            self.assertIn(self.site.label(p), allowed)

    def test_applies_to_never_names_other_clouds(self) -> None:
        text = (REPO / "data/newlook/applies-to.yml").read_text(encoding="utf-8")
        values = yaml.safe_load(text)
        for v in [values["default"], *values["prefixes"].values()]:
            for banned in ("GCC " + "High", "D" + "oD", "Azure " + "Government"):
                self.assertNotIn(banned, v)

    def test_page_context(self) -> None:
        s = self.site
        guide = s.context("docs/books/guides/defender-xdr-implementation.md")
        self.assertEqual(guide["label"], "Implementation guide")
        self.assertEqual(guide["gcc_anchor"], "government-cloud-availability")
        self.assertEqual(len(guide["tabs"]), 1)
        self.assertIn("nl-hub", guide["top"])
        module = s.context("docs/training/hr-driven-identity/03-joiners-and-the-temporary-access-pass.md")
        self.assertIn("Module 3 of 7", module["top"])
        self.assertIn("Related", module["bottom"])
        self.assertIn("watch.html?v=", module["bottom"])
        path = s.context("docs/training/hr-driven-identity/index.md")
        self.assertIn("At a glance", path["top"])
        self.assertIn('data-pagefind-filter="scope">Training', path["top"])
        dp = s.context("docs/books/guides/dp-consolidation.md")
        self.assertIsNone(dp["gcc_anchor"])  # it already has #gcc-availability

    def test_tabs_match_one_code_block(self) -> None:
        for spec in self.site.data["tabs"]["tabs"]:
            body = (REPO / spec["page"]).read_text(encoding="utf-8")
            blocks = [b for b in body.split("```")[1::2] if spec["match"] in b]
            self.assertEqual(len(blocks), 1, f"{spec['page']}: {spec['match']!r} must be in exactly one code block")


class LearnCards(unittest.TestCase):
    def test_entries_match_a_catalog(self) -> None:
        cfg = yaml.safe_load((REPO / verify_learn.DATA.relative_to(REPO)).read_text(encoding="utf-8"))
        entries = verify_learn.entries(cfg)
        self.assertTrue(entries)
        for e in entries:
            self.assertTrue(e["url"].startswith("https://learn.microsoft.com/"), e)
            self.assertNotIn("/en-us/", e["url"])
        fake = {"modules": [{"uid": e["uid"], "url": e["url"].replace(".com/", ".com/en-us/") + "?x=1",
                             "title": e["title"]} for e in entries]}
        self.assertEqual(verify_learn.check(cfg, fake), [])
        first = entries[0]["uid"]
        fake["modules"] = [x for x in fake["modules"] if x["uid"] != first]
        self.assertEqual(len(verify_learn.check(cfg, fake)), sum(1 for e in entries if e["uid"] == entries[0]["uid"]))


if __name__ == "__main__":
    unittest.main()
