"""Tests for scripts/source_watch/review_gate.py: which gated pages wait for review.

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source_watch"))

import report  # noqa: E402
import review_gate as rg  # noqa: E402

PAGE = """---
title: "Chapter 01 — Test"
review-status: pending
---

# Chapter 01

Body text.
"""


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.book = self.root / rg.GATED[0]
        self.book.mkdir(parents=True)
        self.page = self.book / "01-test.md"
        self.page.write_text(PAGE, encoding="utf-8")
        (self.book / "_BRIEF.md").write_text(PAGE, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_new_edition_in_a_deck_link_keeps_the_approval(self):
        url = "https://github.com/WhalerMike/modernization-workbook/releases/download/{}/DW_ADM_01.pptx"
        self.page.write_text(PAGE + "\n[Deck](" + url.format("edition-2026.11.3") + ")\n", encoding="utf-8")
        self.page.write_text(rg.approve(self.page), encoding="utf-8")
        approved = self.page.read_text(encoding="utf-8")
        self.page.write_text(approved.replace("edition-2026.11.3", "edition-2026.12"), encoding="utf-8")
        self.assertEqual(rg.waiting(self.root), [], "a new edition's tag")
        self.page.write_text(approved.replace("DW_ADM_01.pptx", "DW_ADM_02.pptx"), encoding="utf-8")
        self.assertEqual(len(rg.waiting(self.root)), 1, "a link to a different file")
        self.page.write_text(approved.replace("edition-2026.11.3/", "videos-2026-10-23/"), encoding="utf-8")
        self.assertEqual(len(rg.waiting(self.root)), 1, "a link off the edition")

    def test_a_pending_page_waits_and_underscore_files_are_skipped(self):
        rows = rg.waiting(self.root)
        self.assertEqual([r["page"] for r in rows], [f"{rg.GATED[0]}/01-test.md"])
        self.assertEqual(rows[0]["reason"], "not yet reviewed")

    def test_pages_in_a_workbook_subfolder_wait_but_its_underscore_folders_dont(self):
        wb = self.book / "privileged-access"
        (wb / "_verification").mkdir(parents=True)
        (wb / "index.md").write_text(PAGE, encoding="utf-8")
        (wb / "_verification" / "01-test.md").write_text(PAGE, encoding="utf-8")
        pages = [r["page"] for r in rg.waiting(self.root)]
        self.assertEqual(pages, [f"{rg.GATED[0]}/01-test.md", f"{rg.GATED[0]}/privileged-access/index.md"])

    def test_book_19_the_guides_and_training_are_gated_but_other_books_arent(self):
        b19 = self.root / "docs/books/b19-developer-workbook"
        guides = self.root / "docs/books/guides"
        training = self.root / "docs/training"
        b18 = self.root / "docs/books/b18-application-modernization"
        for folder in (b19, guides / "_verification", training / "attribute-driven-migration", training / "_verification", b18):
            folder.mkdir(parents=True)
        (b19 / "01-test.md").write_text(PAGE, encoding="utf-8")
        (guides / "attribute-driven-migration-implementation.md").write_text(PAGE, encoding="utf-8")
        (guides / "attribute-driven-migration.md").write_text(PAGE, encoding="utf-8")
        (guides / "_verification" / "attribute-driven-migration.md").write_text(PAGE, encoding="utf-8")
        (training / "index.md").write_text(PAGE, encoding="utf-8")
        (training / "attribute-driven-migration" / "01-test.md").write_text(PAGE, encoding="utf-8")
        (training / "_verification" / "index.md").write_text(PAGE, encoding="utf-8")
        (b18 / "01-test.md").write_text(PAGE, encoding="utf-8")
        pages = [r["page"] for r in rg.waiting(self.root)]
        self.assertEqual(sorted(pages), sorted([f"{rg.GATED[0]}/01-test.md", "docs/books/b19-developer-workbook/01-test.md",
                                                "docs/books/guides/attribute-driven-migration-implementation.md",
                                                "docs/books/guides/attribute-driven-migration.md",
                                                "docs/training/index.md", "docs/training/attribute-driven-migration/01-test.md"]))

    def test_a_page_without_front_matter_or_review_fields_waits_and_nothing_fails(self):
        (self.book / "02-bare.md").write_text("# No front matter\n\nBody.\n", encoding="utf-8")
        (self.book / "03-no-fields.md").write_text('---\ntitle: "No review fields"\n---\n\nBody.\n', encoding="utf-8")
        rows = {r["page"]: r for r in rg.waiting(self.root)}
        for name in ("02-bare.md", "03-no-fields.md"):
            self.assertEqual(rows[f"{rg.GATED[0]}/{name}"]["reason"], "not yet reviewed")

    def test_an_approved_page_stops_waiting(self):
        self.page.write_text(rg.approve(self.page, dt.date(2026, 11, 2)), encoding="utf-8")
        self.assertEqual(rg.waiting(self.root), [])
        meta = rg.fields(self.page.read_text(encoding="utf-8"))
        self.assertEqual(meta["review-status"], "approved")
        self.assertEqual(meta["last-reviewed"], "2026-11-02")

    def test_a_change_after_approval_reopens_the_review(self):
        self.page.write_text(rg.approve(self.page, dt.date(2026, 11, 2)), encoding="utf-8")
        self.page.write_text(self.page.read_text(encoding="utf-8") + "\nA new paragraph.\n", encoding="utf-8")
        rows = rg.waiting(self.root)
        self.assertEqual(len(rows), 1)
        self.assertIn("changed since it was approved on 2026-11-02", rows[0]["reason"])

    def test_front_matter_edits_and_trailing_spaces_dont_reopen_it(self):
        self.page.write_text(rg.approve(self.page, dt.date(2026, 11, 2)), encoding="utf-8")
        text = self.page.read_text(encoding="utf-8").replace('title: "Chapter 01 — Test"', 'title: "Chapter 01 — Renamed"')
        crlf = text.replace("Body text.", "Body text.   ").replace("\n", "\r\n")
        self.page.write_bytes(crlf.encode("utf-8"))
        self.assertEqual(rg.waiting(self.root), [])

    def test_a_generated_tour_block_doesnt_reopen_it_but_any_other_edit_does(self):
        self.page.write_text(rg.approve(self.page, dt.date(2026, 11, 2)), encoding="utf-8")
        approved = self.page.read_text(encoding="utf-8")
        block = ("<!-- tour:begin (generated by the tour build; not part of the reviewed page) -->\n\n"
                 "::: {.callout-tip}\n## Narrated tour\n:::\n\n<!-- tour:end -->\n\n")
        with_tour = approved.replace("Body text.", block + "Body text.")
        self.page.write_text(with_tour, encoding="utf-8")
        self.assertEqual(rg.waiting(self.root), [])
        for edited in (with_tour.replace("Body text.", "Body text, edited."),  # outside the markers
                       with_tour.replace("# Chapter 01\n", "# Chapter 01\n\nNew line.\n"),
                       with_tour.replace("<!-- tour:end -->\n\n", "<!-- tour:end -->\n\nSlipped in.\n\n"),
                       with_tour.replace("<!-- tour:end -->", "<!-- tour:ended -->"),  # a broken marker hides nothing
                       with_tour.replace("<!-- tour:end -->\n\n", "") + "\nAdded.\n\n" + block):  # nor do two blocks
            self.page.write_text(edited, encoding="utf-8")
            self.assertEqual(len(rg.waiting(self.root)), 1, edited)

    def test_a_generated_kit_capture_doesnt_reopen_it_but_any_other_edit_does(self):
        self.page.write_text(rg.approve(self.page, dt.date(2026, 11, 2)), encoding="utf-8")
        approved = self.page.read_text(encoding="utf-8")
        block = ("   <!-- capture:begin 01-1 (generated by scripts/kit_captures.py; not part of the reviewed page) -->\n\n"
                 "   ![What the terminal shows](captures/01-1.png)\n\n   <!-- capture:end -->\n\n")
        with_capture = approved.replace("Body text.", block + "Body text.")
        self.page.write_text(with_capture, encoding="utf-8")
        self.assertEqual(rg.waiting(self.root), [])
        for edited in (with_capture.replace("Body text.", "Body text, edited."),
                       with_capture.replace("   <!-- capture:end -->\n\n", "   <!-- capture:end -->\n\nSlipped in.\n\n"),
                       with_capture.replace("   <!-- capture:end -->", "<!-- capture:end -->"),  # the end must match the begin's indent
                       with_capture.replace("<!-- capture:end -->", "<!-- capture:ended -->")):
            self.page.write_text(edited, encoding="utf-8")
            self.assertEqual(len(rg.waiting(self.root)), 1, edited)

    def test_generated_lab_links_dont_reopen_it_but_any_other_edit_does(self):
        self.page.write_text(rg.approve(self.page, dt.date(2026, 11, 2)), encoding="utf-8")
        approved = self.page.read_text(encoding="utf-8")
        block = ("<!-- labs:begin try-g4 (generated by scripts/generate_labs.py; not part of the reviewed page) -->\n\n"
                 "::: {.callout-tip}\n## Try it: G4\n- [Chapter 01, Lab 1](x.md#lab-1)\n:::\n\n<!-- labs:end -->\n\n")
        with_labs = approved.replace("Body text.", block + "Body text.")
        self.page.write_text(with_labs, encoding="utf-8")
        self.assertEqual(rg.waiting(self.root), [])
        for edited in (with_labs.replace("Body text.", "Body text, edited."),
                       with_labs.replace("<!-- labs:end -->\n\n", "<!-- labs:end -->\n\nSlipped in.\n\n"),
                       with_labs.replace("<!-- labs:end -->", "<!-- labs:ended -->")):
            self.page.write_text(edited, encoding="utf-8")
            self.assertEqual(len(rg.waiting(self.root)), 1, edited)

    def test_the_generated_revision_history_doesnt_reopen_it_but_any_other_edit_does(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import generate_revisions as gr

        footnoted = PAGE.replace("Body text.", "Body text.[^a]") + "\n[^a]: A note.\n"
        for page in (PAGE, footnoted):
            self.page.write_text(page, encoding="utf-8")
            self.page.write_text(rg.approve(self.page, dt.date(2026, 11, 2)), encoding="utf-8")
            approved = self.page.read_text(encoding="utf-8")

            def section(words):
                return f"{gr.REV_START}\n\n## Version and revision history {{#version-history}}\n\n{words}\n\n{gr.REV_END}\n"

            with_history = gr.place(approved, section("Not in an edition yet."))
            self.assertIn(gr.REV_END, with_history)
            self.page.write_text(with_history, encoding="utf-8")
            self.assertEqual(rg.waiting(self.root), [], "adding the section")
            self.page.write_text(gr.place(with_history, section("| 1.0 | 2026.10 | First edition |")), encoding="utf-8")
            self.assertEqual(rg.waiting(self.root), [], "regenerating it for a new edition")
            for edited in (with_history.replace("Body text.", "Body text, edited."),   # outside the markers
                           with_history.replace(gr.REV_END + "\n", gr.REV_END + "\n\nSlipped in.\n"),
                           with_history.replace(gr.REV_START, "Before it.\n\n" + gr.REV_START),
                           with_history.replace(gr.REV_END, "<!-- revisions:ended -->")):  # a broken marker hides nothing
                self.page.write_text(edited, encoding="utf-8")
                self.assertEqual(len(rg.waiting(self.root)), 1, edited)

    def test_approving_twice_keeps_one_set_of_fields(self):
        once = rg.approve(self.page, dt.date(2026, 11, 2))
        self.page.write_text(once, encoding="utf-8")
        twice = rg.approve(self.page, dt.date(2026, 11, 3))
        self.assertEqual(twice.count("review-status:"), 1)
        self.assertEqual(twice.count("reviewed-sha256:"), 1)
        self.assertIn("last-reviewed: 2026-11-03", twice)


class Report(unittest.TestCase):
    def test_waiting_pages_make_a_section_and_count_as_findings(self):
        results = {"week_of": "2026-11-02", "review_gate": [{"page": "docs/books/b19-developer-workbook/01-x.md", "title": "Chapter 01 — X",
                                    "reason": "not yet reviewed", "last_reviewed": ""}]}
        self.assertTrue(report.has_findings(results))
        text = report.render(results)
        self.assertIn("## Gated pages awaiting review", text)
        self.assertIn("not yet reviewed", text)

    def test_no_waiting_pages_no_section(self):
        self.assertFalse(report.has_findings({"review_gate": []}))
        self.assertNotIn("## Gated pages awaiting review", report.render({"week_of": "2026-11-02", "review_gate": []}))


class RootInclude(unittest.TestCase):
    """A page that includes a file from the repository root hashes as that file's text,
    so a change to the file reopens the page's review (using-fmw-with-ai.qmd and AI-GUIDE.md)."""

    HEAD = '---\ntitle: "X"\nreview-status: approved\n---\n\n'

    def test_root_include_hashes_the_included_text(self):
        guide = (rg.ROOT / "AI-GUIDE.md").read_text(encoding="utf-8")
        wrapper = self.HEAD + "{{< include /AI-GUIDE.md >}}\n"
        self.assertEqual(rg.body_sha256(wrapper), rg.body_sha256(self.HEAD + guide))
        self.assertNotEqual(rg.body_sha256(wrapper), rg.body_sha256(self.HEAD + "{{< include /missing.md >}}\n"))

    def test_relative_include_unchanged(self):
        # A relative include is not read: the line itself is hashed, as before.
        text = self.HEAD + "{{< include _part.md >}}\n"
        self.assertNotEqual(rg.body_sha256(text), rg.body_sha256(self.HEAD + "Other text\n"))
        self.assertIn("include _part.md", rg.ROOT_INCLUDE.sub("", text))

    def test_ai_guide_page_is_gated(self):
        self.assertIn("using-fmw-with-ai.qmd", rg.GATED)


if __name__ == "__main__":
    unittest.main()
