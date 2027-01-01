"""Tests for scripts/check_consistency.py and the Word filter's callout titles.

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_consistency as cc  # noqa: E402

FILTER = Path(__file__).resolve().parents[1] / "bundle-filter.lua"
GOOD = "---\ntitle: x\n---\n# Chapter 01\n\n## One\n\nText.\n\n## Key takeaways\n\n- a\n"


class Rules(unittest.TestCase):
    def rules(self, **files):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in files.items():
                rel = "docs/books/index.md" if name == "books" else f"docs/books/b05-devices/{name.replace('_', '-')}.md"
                page = root / rel
                page.parent.mkdir(parents=True, exist_ok=True)
                page.write_text(text, encoding="utf-8")
            return sorted({f["rule"] for f in cc.check(root)})

    def test_clean_chapter(self):
        self.assertEqual(self.rules(**{"01_a": GOOD}), [])

    def test_closing_inside_a_callout_counts(self):
        page = "# C\n\n## One\n\n::: {.callout-note}\n## Key takeaways\n\n1. a\n:::\n"
        self.assertEqual(self.rules(**{"01_a": page}), [])

    def test_missing_closing(self):
        self.assertEqual(self.rules(**{"01_a": "# C\n\n## One\n\nText.\n"}), ["C2"])

    def test_program_experience_is_ignored_in_code(self):
        self.assertEqual(self.rules(**{"01_a": GOOD + "\nIn the program's experience it is slow.\n"}), ["C3"])
        self.assertEqual(self.rules(**{"01_a": GOOD + "\n```text\nin the program's experience\n```\n"}), [])

    def test_code_needs_a_test_statement(self):
        code = "\n```powershell\nGet-ADUser\n```\n"
        self.assertEqual(self.rules(**{"01_a": GOOD + code}), ["C4"])
        self.assertEqual(self.rules(**{"01_a": GOOD + "\nNot tested against a production forest.\n" + code}), [])

    def test_checking_dates(self):
        note = GOOD + "\n[^a]: Learn, <https://x> (accessed Dec 24, 2026).\n"
        old = "Every external claim was checked against a source between October 20 and October 30, 2026.\n"
        new = "Every external claim was first checked against a source on October 20, 2026; later checks are dated.\n"
        self.assertEqual(self.rules(index=old, **{"01_a": note}), ["C5"])
        self.assertEqual(self.rules(index=new, **{"01_a": note}), [])

    def test_status_notice_names_later_drafts(self):
        books = "| **B05** | **[Devices](b05-devices/index.md)** | **Why?** | **Draft** | 1 |\n"
        late = GOOD.replace("title: x", "title: x\nstatus: draft")
        notice = "## Status \u2014 baseline book\nComplete.{}\n"
        self.assertEqual(self.rules(books=books, index=notice.format(""), **{"02_b": late}), ["C1"])
        self.assertEqual(self.rules(books=books, index=notice.format(" [Chapter 02](02-b.md) is a draft."), **{"02_b": late}), [])


@unittest.skipUnless(shutil.which("pandoc"), "needs pandoc")
class CalloutTitles(unittest.TestCase):
    def blocks(self, title):
        page = f"# C\n\n::: {{.callout-note}}\n## {title} {{#here}}\n\nText.\n:::\n"
        out = subprocess.run(["pandoc", "-t", "json", "--lua-filter", str(FILTER)], input=page,
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout
        return json.loads(out)["blocks"][1]["c"][1][0]

    def test_title_is_bold_text_and_keeps_its_anchor(self):
        first = self.blocks("Illustrative code")
        self.assertEqual(first["t"], "Para")
        self.assertEqual(first["c"][0]["t"], "Span")
        self.assertEqual(first["c"][0]["c"][0][0], "here")

    def test_closing_section_stays_a_heading(self):
        self.assertEqual(self.blocks("What this chapter establishes")["t"], "Header")


if __name__ == "__main__":
    unittest.main()
