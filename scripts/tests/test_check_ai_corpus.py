"""Tests for scripts/check_ai_corpus.py: the AI guide's data files name real paths.

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_ai_corpus as cc  # noqa: E402

CORPUS = """routes:
  - id: a
    question: "Q"
    start: [docs/x.md]
    books: [docs/missing.md]
"""
TESTS = """elements:
  evidence: "evidence"
tests:
  - id: 1
    question: "Q"
    route: b
    pages: [docs/x.md]
    elements: [evidence, made-up]
"""


class Repository(unittest.TestCase):
    def test_repository_files_are_clean(self):
        self.assertEqual(cc.problems(), [])


class Problems(unittest.TestCase):
    def test_missing_path_unknown_route_and_element(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data/ai").mkdir(parents=True)
            (root / "docs").mkdir()
            (root / "docs/x.md").write_text("x", encoding="utf-8")
            (root / cc.CORPUS).write_text(CORPUS, encoding="utf-8")
            (root / cc.TESTS).write_text(TESTS, encoding="utf-8")
            found = "\n".join(cc.problems(root))
        self.assertIn("no such file: docs/missing.md", found)
        self.assertIn("route 'b'", found)
        self.assertIn("'made-up'", found)
        self.assertNotIn("docs/x.md", found)


if __name__ == "__main__":
    unittest.main()
