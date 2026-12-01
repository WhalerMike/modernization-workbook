#!/usr/bin/env python3
"""Fill the Chapters, Pages and Last updated columns of the books table.

docs/books/index.md lists every planned and published book. For each row
that links a published book (`bNN-folder/index.md`), this script counts:

- Chapters: numbered (and runbook) chapters, plus appendices (`12 + 2 app.`).
- Pages: the estimated page count of the book's Word edition (with chapter
  endnotes): one page per 725 words, per 6 table rows and per half a
  diagram (2 pages each), rounded to the nearest 5. Fitted to the real Word
  page counts of Books 02, 06, 10 and 11 (October 2026), each within 7%.
- Status: reads Baseline once every chapter and appendix of the book says
  `status: baseline` (set at the baseline cut by scripts/set_baseline_status.py),
  and Draft as soon as any one of them says `status: draft` (a chapter or
  appendix added after the cut). Otherwise it stays as written.
- Last updated: the date of the latest commit that touched the book's
  chapters or its diagrams (`git log`).
- Word: a link to the book's Word edition, `downloads/<folder>-bundle.docx`,
  which the deploy builds (scripts/build_bundles.py) for every published book.

Runs as a Quarto pre-render script (see `project: pre-render` in
_quarto.yml) and can be run by hand: `python scripts/generate_book_metrics.py`.
In a shallow clone git history can't date the books, so the dates already
in the table are kept. Planned books get a dash in each column.

Standard library only, so the build needs no extra Python packages.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ROOT / "docs" / "books"
INDEX = BOOKS / "index.md"
HEADER = "| Book | Topic | Opening question | Status | Chapters | Pages | Last updated | Word |"
RULE = "|---|---|---|---|---:|---:|---|---|"
WORDS_PER_PAGE = 725
ROWS_PER_PAGE = 6
PAGES_PER_DIAGRAM = 2
DASH = "—"

FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
LINK_TARGET = re.compile(r"\]\([^)]*\)")
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’.-]*")


def git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return ""
    return out.stdout.strip()


def chapter_files(folder: Path) -> list[Path]:
    """Numbered chapters, plus runbook chapters (`r01-…`, Book 06)."""
    return sorted(folder.glob("[0-9][0-9]-*.md")) + sorted(folder.glob("r[0-9][0-9]-*.md"))


def book_pages(folder: Path) -> list[Path]:
    pages = [folder / "index.md"] if (folder / "index.md").exists() else []
    pages += chapter_files(folder) + sorted(folder.glob("appendix-*.md"))
    return pages


STATUS = re.compile(r"^status:[ ]*[\"']?(\w+)", re.M)


def book_status(folder: Path) -> str:
    """`baseline` once every chapter and appendix says `status: baseline` (the baseline cut,
    scripts/set_baseline_status.py); `draft` when any one says `status: draft` (added after the
    cut); else an empty string and the table's own label stays."""
    found = set()
    for page in chapter_files(folder) + sorted(folder.glob("appendix-*.md")):
        text = page.read_text(encoding="utf-8").replace(chr(13) + chr(10), chr(10))
        m = FRONT_MATTER.match(text)
        s = STATUS.search(m.group(0)) if m else None
        found.add(s.group(1).lower() if s else "")
    if found == {"baseline"}:
        return "baseline"
    return "draft" if "draft" in found else ""


def word_link(folder: Path) -> str:
    """The book's Word edition, from docs/books/index.md: the deploy's downloads/<folder>-bundle.docx."""
    book = f"Book {folder.name[1:3]}"
    return f"[Download](../../downloads/{folder.name}-bundle.docx){{aria-label=\"Download {book} in Word\"}}"


def metrics(folder: Path, dated: bool, old_date: str) -> tuple[str, str, str]:
    chapters = len(chapter_files(folder))
    appendices = len(list(folder.glob("appendix-*.md")))
    words = diagrams = rows = 0
    for page in book_pages(folder):
        text = page.read_text(encoding="utf-8").replace("\r\n", "\n")
        text = COMMENT.sub("", FRONT_MATTER.sub("", text))
        diagrams += text.count("![")
        rows += sum(1 for row in text.split("\n") if row.startswith("|"))
        words += len(WORD.findall(LINK_TARGET.sub("]", text)))
    estimate = words / WORDS_PER_PAGE + rows / ROWS_PER_PAGE + diagrams * PAGES_PER_DIAGRAM
    pages = max(5, int(round(estimate / 5.0)) * 5)
    count = f"{chapters} + {appendices} app." if appendices else str(chapters)
    date = old_date
    if dated:
        rel = folder.relative_to(ROOT).as_posix()
        diagrams_dir = f"docs/images/diagrams/{folder.name}"
        date = git("log", "-1", "--format=%cs", "--", rel, diagrams_dir) or old_date or DASH
    return count, f"{pages:,}", date


def main() -> int:
    lines = INDEX.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    dated = git("rev-parse", "--is-shallow-repository") == "false"
    out, changed, in_table = [], False, False
    seen: set[str] = set()   # a book listed twice (e.g. after a bad merge) keeps its first row
    for i, line in enumerate(lines):
        if line.startswith("| Book | Topic |"):
            out.append(HEADER)
            in_table = True
            continue
        if line.startswith("|---") and i and lines[i - 1].startswith("| Book | Topic |"):
            out.append(RULE)
            continue
        # Only rows of the books table: other tables on the page (the crosswalk) also start with a book number.
        in_table = in_table and line.startswith("|")
        if not in_table or not re.match(r"\|\s*(\*\*)?B\d\d", line):
            out.append(line)
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] in seen:
            continue
        seen.add(cells[0])
        base, old_date = cells[:4], cells[6] if len(cells) > 6 else ""
        link = re.search(r"\]\((b\d\d-[^/)]+)/index\.md\)", base[1])
        if link and (BOOKS / link.group(1)).is_dir():
            extra = (*metrics(BOOKS / link.group(1), dated, old_date if old_date != DASH else ""),
                     word_link(BOOKS / link.group(1)))
            status = book_status(BOOKS / link.group(1))
            if status == "baseline":
                base[3] = base[3].replace("Draft", "Baseline")
            elif status == "draft":
                base[3] = base[3].replace("Baseline", "Draft")
        else:
            extra = (DASH, DASH, DASH, DASH)
        out.append("| " + " | ".join(base + list(extra)) + " |")
    text = "\n".join(out)
    if text != "\n".join(lines):
        changed = True
        INDEX.write_text(text, encoding="utf-8", newline="\n")
    print(f"book metrics: {'updated' if changed else 'unchanged'} {INDEX.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
