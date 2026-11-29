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


FOREST_HTML = PAPER / "forest-readiness-paper.html"
FOREST_DOCX = PAPER / "forest-readiness-paper.docx"
FOREST_SITE_COPY = SITE_COPY.parent / "Forest_Readiness_Decision_Paper.docx"


def forest() -> str:
    return FOREST_HTML.read_text(encoding="utf-8")


def test_forest_paper_eight_decisions_each_with_a_record():
    s = forest()
    assert len(re.findall(r'<div class="num">(?:Part 2 · )?Decision [1-8]</div>', s)) == 8
    assert s.count('<table class="record">') == 9  # one per decision, and the closing record
    for topic in ("KDS root key", "OUs", "create a gMSA", "password interval", "encryption", "dMSAs", "Tier 0", "naming"):
        assert topic in s, topic


def test_forest_paper_stands_alone():
    s = forest()
    assert not re.search(r"WD-\d+|Book \d+|\bFMW\b|msapipe|fmpassess|fmphelpde?sk|decision-register", s)
    assert not re.search(r"\bUIAO\b|\bSAM\b", s)
    assert "satisf" not in s.lower()
    for url in set(re.findall(r'href="(https?://[^"]+)"', s)):
        assert url.startswith(("https://learn.microsoft.com/", "https://www.akamai.com/", "https://fonts.googleapis.com")), url


def test_forest_paper_checks_only_read():
    # The readiness table's commands only read: Get- cmdlets and dsacls with no grant.
    s = forest()
    table = s[s.index("<h2>Read the forest first</h2>"):s.index("<h2>Putting it in place</h2>")]
    commands = re.findall(r"<td><code>(.*?)</code></td>", table)
    assert len(commands) == 5
    for c in commands:
        assert re.match(r"\(?Get-|dsacls \"", c), c
        assert "/G" not in c and not re.search(r"\b(Add|New|Set|Remove)-", c), c


def test_forest_word_copy_is_built_and_served():
    with zipfile.ZipFile(FOREST_DOCX) as z:
        assert len([n for n in z.namelist() if n.startswith("word/media/")]) == 2
        body = z.read("word/document.xml").decode("utf-8")
        footer = "".join(z.read(n).decode("utf-8") for n in z.namelist() if n.startswith("word/footer"))
    assert "Record of decisions" in body
    assert "Forest readiness decision paper" in footer
    assert FOREST_SITE_COPY.read_bytes() == FOREST_DOCX.read_bytes()
