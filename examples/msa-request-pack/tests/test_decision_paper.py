"""The decision paper: stand-alone, neutral, six decisions each with a record to fill in (standard library only)."""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]
PAPER = PACK / "decision-paper"
HTML = PAPER / "msa-decision-paper.html"
DOCX = PAPER / "msa-decision-paper.docx"
SITE_COPY = PACK.parents[1] / "docs" / "books" / "guides" / "files" / "MSA_Change_Decision_Paper.docx"


def text() -> str:
    return HTML.read_text(encoding="utf-8")


def test_six_decisions_each_with_a_record():
    s = text()
    assert len(re.findall(r'<div class="num">(?:Part 2 · )?Decision [1-6]</div>', s)) == 6
    assert s.count('<table class="record">') == 7  # one per decision, and the closing record
    for n in range(1, 7):
        assert f"Decision {n} record" in s


def test_stands_alone():
    # The paper is read by people who haven't read the workbook: no decision numbers, books or program names.
    s = text()
    assert not re.search(r"WD-\d+|Book \d+|\bFMW\b|msapipe|fmpassess|decision-register", s)
    assert not re.search(r"\bUIAO\b|\bSAM\b", s)
    assert "satisf" not in s.lower()


def test_no_waiting_period_suggested():
    s = text()
    assert "&lt;days&gt; days" in s
    assert not re.search(r"(?i)thirty days|\b(30|60|90) days disabled", s)


def test_sources_are_learn_and_akamai_only():
    links = set(re.findall(r'href="(https?://[^"]+)"', text()))
    assert links
    for url in links:
        assert url.startswith(("https://learn.microsoft.com/", "https://www.akamai.com/", "https://fonts.googleapis.com")), url


def test_word_copy_is_built_and_served():
    assert DOCX.is_file()
    with zipfile.ZipFile(DOCX) as z:
        assert len([n for n in z.namelist() if n.startswith("word/media/")]) == 5
        body = z.read("word/document.xml").decode("utf-8")
    assert "Record of decisions" in body
    assert SITE_COPY.read_bytes() == DOCX.read_bytes()
