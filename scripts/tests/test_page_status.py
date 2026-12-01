"""Tests for scripts/page_status.py: the one status label a page shows.

    python -m pytest -q scripts/tests/test_page_status.py
"""
from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source_watch"))

import page_status as ps  # noqa: E402
import review_gate as rg  # noqa: E402

BODY = "\n# Chapter\n\nBody text.\n"
TODAY = dt.date(2026, 11, 30)


def page(*fields: str, body: str = BODY) -> str:
    return "---\ntitle: \"Test\"\n" + "".join(f + "\n" for f in fields) + "---\n" + body


def approved(*fields: str, body: str = BODY, date: str = "2026-11-29") -> str:
    sha = rg.body_sha256(page(body=body))
    return page("review-status: approved", f"reviewed-sha256: {sha}", f"last-reviewed: {date}", *fields, body=body)


class Status(unittest.TestCase):
    def label(self, text: str, gated: bool = False) -> str | None:
        s = ps.status(text, gated=gated, today=TODAY)
        return s["label"] if s else None

    def test_approved_page_never_says_draft(self):
        # The case the clarity review found on 166 pages: research-status draft, status draft, approved.
        text = approved("status: draft", "research-status: draft")
        s = ps.status(text, gated=True, today=TODAY)
        self.assertEqual(s["label"], ps.REVIEWED)
        self.assertEqual(s["text"], "")
        self.assertEqual(s["reviewed"], "2026-11-29")

    def test_changed_since_review(self):
        text = approved("research-status: draft").replace("Body text.", "Body text, edited.")
        s = ps.status(text, gated=True, today=TODAY)
        self.assertEqual(s["label"], ps.CHANGED)
        self.assertIn("2026-11-29", s["text"])

    def test_pending_and_unreviewed_gated_pages_await_review(self):
        self.assertEqual(self.label(page("review-status: pending", "status: draft")), ps.AWAITING)
        self.assertEqual(self.label(page("status: draft"), gated=True), ps.AWAITING)

    def test_edition_then_research_status(self):
        self.assertEqual(self.label(page("status: baseline")), ps.BASELINE)
        self.assertEqual(self.label(page("status: draft")), ps.DRAFT)
        self.assertEqual(self.label(page("research-status: draft")), ps.DRAFT)
        self.assertEqual(self.label(page('research-status: "in review"')), ps.AWAITING)
        self.assertIsNone(self.label(page()))

    def test_only_cautions_get_a_callout(self):
        self.assertEqual(ps.status(page("status: baseline"), today=TODAY)["text"], "")
        self.assertEqual(ps.status(page("status: draft"), today=TODAY)["tone"], "warning")
        old = ps.status(approved(date="2026-07-01"), gated=True, today=TODAY)
        self.assertEqual(old["label"], ps.REVIEWED)
        self.assertEqual(old["tone"], "warning")
        self.assertIn("2026-07-01", old["text"])

    def test_banner_text_uses_the_workbook_voice(self):
        for text in ps.TEXT.values():
            self.assertNotIn("program", text.lower())
            self.assertNotIn("production guidance", text.lower())

    def test_status_fields_are_outside_the_gate_fingerprint(self):
        # Changing or removing the status fields must not reopen a review.
        text = approved("status: draft", "research-status: draft")
        edited = text.replace("status: draft\nresearch-status: draft\n", "status: baseline\n")
        self.assertNotEqual(text, edited)
        self.assertEqual(rg.body_sha256(text), rg.body_sha256(edited))
        self.assertEqual(self.label(edited, gated=True), ps.REVIEWED)


class Repository(unittest.TestCase):
    def test_no_approved_page_in_the_repository_says_draft(self):
        st = ps.Statuses(ps.ROOT)
        for rel in sorted(st.gated):
            text = (ps.ROOT / rel).read_text(encoding="utf-8")
            if (rg.fields(text).get("review-status") or "").lower() == "approved":
                self.assertIn(st.of(rel)["label"], (ps.REVIEWED, ps.CHANGED), rel)


if __name__ == "__main__":
    unittest.main()
