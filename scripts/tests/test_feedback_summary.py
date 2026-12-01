"""Tests for scripts/feedback_summary.py and the page-feedback form it reads."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import feedback_summary as fs  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
FORM = REPO / ".github/ISSUE_TEMPLATE/page-feedback.yml"


def body(page: str = "", search: str = "", useful: str = "No", role: str = "") -> str:
    """An issue body as GitHub writes it from the page-feedback form."""
    return (f"### Page\n\n{page or fs.NO_RESPONSE}\n\n### Search\n\n{search or fs.NO_RESPONSE}\n\n"
            f"### Was it useful?\n\n{useful}\n\n### What were you trying to do, and what was missing or wrong?\n\n"
            f"Looked for the KDS key wait.\n\n### Your role (optional)\n\n{role or fs.NO_RESPONSE}\n")


class Form(unittest.TestCase):
    def test_the_form_has_the_fields_the_summary_reads(self) -> None:
        form = yaml.safe_load(FORM.read_text(encoding="utf-8"))
        self.assertEqual(form["labels"], [fs.LABEL])
        labels = {item["attributes"]["label"]: item.get("id") for item in form["body"] if item["type"] != "markdown"}
        self.assertEqual(labels, {k: v for k, v in fs.FIELDS.items()})

    def test_the_roles_are_the_sites(self) -> None:
        form = yaml.safe_load(FORM.read_text(encoding="utf-8"))
        roles = next(i for i in form["body"] if i.get("id") == "role")["attributes"]["options"]
        site = [r["name"] for r in yaml.safe_load((REPO / "data/catalog-overrides.yml").read_text(encoding="utf-8"))["roles"]]
        self.assertEqual(roles, site + ["Other"])


class Summary(unittest.TestCase):
    def test_parse_and_page(self) -> None:
        a = fs.parse_body(body(page=fs.SITE + "docs/books/guides/gmsa-quick-create.html", role="Developer"))
        self.assertEqual(a["useful"], "No")
        self.assertNotIn("search", a)
        self.assertEqual(fs.page_of(a["page"]), "docs/books/guides/gmsa-quick-create.md")
        self.assertEqual(fs.page_of(fs.SITE), "docs/new-look/index.md")
        self.assertEqual(fs.page_of(""), "(no page)")

    def test_summary_by_page_task_search_and_role(self) -> None:
        guide = fs.SITE + "docs/books/guides/one-page-ask.html"
        issues = [
            {"number": 1, "state": "OPEN", "createdAt": "2026-12-02", "body": body(page=guide, useful="No")},
            {"number": 2, "state": "CLOSED", "createdAt": "2026-12-03", "body": body(page=guide, useful="Partly", role="Executive")},
            {"number": 3, "state": "OPEN", "createdAt": "2026-12-04",
             "body": body(page=fs.SITE + "docs/new-look/search.html?q=kds", search="KDS root key")},
            {"number": 4, "state": "OPEN", "createdAt": "2026-09-01", "body": body(page=guide)},
        ]
        report = fs.summarize(issues, fs.task_pages(), since="2026-10-01")
        self.assertIn("3 report(s) since 2026-10-01", report)
        self.assertIn("| `docs/books/guides/one-page-ask.md` | 2 | 1 | 1 | 1 |", report)
        self.assertIn("| Brief leadership | 2 | 1 | 1 | 1 |", report)
        self.assertIn("| kds root key | 1 | #3 |", report)
        self.assertIn("- Executive: 1", report)

    def test_no_feedback(self) -> None:
        self.assertIn("No feedback yet.", fs.summarize([], {}))


if __name__ == "__main__":
    unittest.main()
