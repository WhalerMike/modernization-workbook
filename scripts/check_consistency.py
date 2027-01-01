#!/usr/bin/env python3
"""Report where published pages break the workbook's consistency rules. Changes nothing.

    python scripts/check_consistency.py                 # summary
    python scripts/check_consistency.py --csv out.csv   # every finding, one row each
    python scripts/check_consistency.py --strict        # exit 1 on any Fix finding

Result is one of:
  Fix      a page breaks a rule the workbook already has, or contradicts itself
  Decide   no written rule covers it yet: adopt the proposed rule, then fix
  Look     a likely case that needs a person to read it

Rules:
  C1  a book's own status notice agrees with the Books page
  C2  a chapter ends with a closing section
  C3  the model program is not given experience it cannot have
  C4  a page with runnable code says whether the code was tested
  C5  a book's stated checking dates cover its footnotes' access dates
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Book 19 and the Book 06 runbooks follow their own templates, so they are not held to C2.
CHAPTER = re.compile(r"docs/books/b(?!19)\d\d-[^/]+/\d\d-[^/]+\.md$")
# The folders _quarto.yml renders.
PUBLISHED = {"books", "presentations", "inspiration", "about", "reference", "training", "evaluations",
             "project-plans", "topics", "new-look", "research"}
# The closing title every chapter should use. "What this chapter establishes" is as common today;
# change this one line to choose it instead.
STANDARD = "Key takeaways"
CLOSING = ("What this chapter establishes", "Key takeaways")
# Chapters about who owns the work end with this table on purpose.
WHO_CLOSING = "What changes, in one table"
# Same job, another name.
CLOSING_LIKE = re.compile(
    r"^(What leadership should take from this|What to take from this.*|The argument in brief|"
    r"The bottom line|Conclusion|Summary|In short|The .* in five sentences)$", re.I)
NOT_CONTENT = re.compile(r"^(Continue the (book|series)|In this (chapter|appendix|runbook)|Notes|Sources)$", re.I)
PROGRAM = re.compile(r"(?:in )?the program['\u2019]s experience", re.I)
CODE = re.compile(r"^(powershell|pwsh|bash|sh|shell|python|kusto|kql|sql|bicep|terraform|hcl|azurecli|ansible)$", re.I)
TESTED = re.compile(
    r"illustrative|(?:n't|not|never|been|is|was|were|are) (?:yet )?(?:been )?(?:tested|run) (?:against|in|on|with)|"
    r"tests? pass|no tenant|fixtures", re.I)
MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
DATE = r"([A-Z][a-z]{2,8})\.? (\d{1,2}), (20\d\d)"
READ = re.compile(r"(?:accessed|re-?checked|read|checked|verified)(?: on)? " + DATE)
WINDOW = re.compile(
    r"Every external claim[^.]{0,120}?between ([A-Z][a-z]{2,8}) (\d{1,2})(?:, (20\d\d))? and "
    r"(?:([A-Z][a-z]{2,8}) )?(\d{1,2}), (20\d\d)")
SINGLE = re.compile(r"Every external claim[^.]{0,120}? (?:on|as of|by) " + DATE)


def lines_of(text):
    """(number, line, callout title?) outside front matter and code; and the fenced languages."""
    out, langs, fence, divs, front = [], [], None, [], text.startswith("---\n")
    fresh = False
    for n, line in enumerate(text.split("\n"), 1):
        if front:
            if n > 1 and line.strip() == "---":
                front = False
            continue
        m = re.match(r"^\s*(`{3,}|~{3,})\s*\{?\.?([\w-]*)", line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not m.group(2):
                fence = None
            continue
        if m:
            fence = m.group(1)
            langs.append((n, m.group(2)))
            fresh = False
            continue
        d = re.match(r"^\s*:{3,}\s*(.*)$", line)
        if d:
            if d.group(1).strip():
                callout = ".callout" in d.group(1)
                divs.append(callout)
                fresh = callout
            elif divs:
                divs.pop()
                fresh = False
            continue
        title = fresh and re.match(r"^#{1,6} ", line)
        if line.strip():
            fresh = False
        out.append((n, line, bool(title)))
    return out, langs


def heading(line):
    m = re.match(r"^(#{1,6}) (.*?)(?:\s*\{([^}]*)\})?\s*$", line)
    return (len(m.group(1)), m.group(2), m.group(3) or "") if m else None


def day(mon, d, y):
    try:
        return dt.date(int(y), MONTHS[mon[:3].lower()], int(d))
    except (KeyError, ValueError):
        return None


def pages(root):
    for p in sorted((root / "docs").rglob("*.md")):
        rel = p.relative_to(root)
        if rel.parts[1] not in PUBLISHED and len(rel.parts) > 2:
            continue
        if not any(part.startswith("_") for part in rel.parts):
            yield rel.as_posix(), p.read_text(encoding="utf-8", errors="replace")


def check(root):
    found = []

    def add(rule, kind, rel, line, what, fix):
        found.append(dict(rule=rule, result=kind, page=rel, line=line, found=what, fix=fix))

    table = {}
    index = root / "docs/books/index.md"
    if index.exists():
        for m in re.finditer(r"^\| \*\*B(\d\d)\*\*.*?\|\s*\*\*(Draft|Baseline)\*\*\s*\|", index.read_text(encoding="utf-8"), re.M):
            table[m.group(1)] = m.group(2)
    windows, newest, drafts = {}, {}, collections.defaultdict(list)

    for rel, text in pages(root):
        body, langs = lines_of(text)
        plain = "\n".join(l for _, l, _ in body)
        book = re.match(r"docs/books/b(\d\d)-", rel)
        book = book.group(1) if book else None

        if book and re.search(r"^status: *draft", text[:6000], re.M):
            drafts[book].append(Path(rel).name)
        if book and rel.endswith("/index.md"):
            for n, l, _ in body:
                h = heading(l)
                if h and h[1].lower().startswith("status") and "baseline" in h[1].lower():
                    notice = next((x for k, x, _ in body if k > n and x.strip()), "")
                    windows.setdefault(book, {})["status"] = (rel, n, notice)
            # "first checked ...; later checks are dated in the footnotes" (Book 02) stays true as notes are added.
            dated = re.search(r"Every external claim was first checked", plain)
            m = None if dated else WINDOW.search(plain)
            if dated:
                pass
            elif m:
                y = m.group(6)
                windows.setdefault(book, {})["dates"] = (rel, m.group(0), day(m.group(4) or m.group(1), m.group(5), y))
            else:
                m = SINGLE.search(plain)
                if m:
                    windows.setdefault(book, {})["dates"] = (rel, m.group(0), day(*m.groups()))
            if m:
                at = next((n for n, l, _ in body if "Every external claim" in l), 1)
                windows[book]["line"] = at
        elif book:
            for n, l, _ in body:
                for m in READ.finditer(l):
                    d = day(*m.groups())
                    if d and (book not in newest or d > newest[book][0]):
                        newest[book] = (d, rel, n)

        if CHAPTER.search(rel):
            heads = [(n, heading(l)[1]) for n, l, t in body if heading(l) and heading(l)[0] == 2]
            heads = [(n, h) for n, h in heads if not NOT_CONTENT.match(h)]
            names = [h for _, h in heads]
            part = re.search(r"^part: *(\w+)", text[:6000], re.M)
            who = part and part.group(1) == "Who" and WHO_CLOSING in names
            if STANDARD not in names and not who:
                like = [(n, h) for n, h in heads if h in CLOSING or CLOSING_LIKE.match(h)]
                last = heads[-1] if heads else (1, "no sections")
                if like:
                    add("C2", "Decide", rel, like[-1][0], f'Closes with "{like[-1][1]}"', f'Rename to "{STANDARD}"')
                else:
                    add("C2", "Decide", rel, last[0], f'No closing summary; last section is "{last[1]}"',
                        f'Write a "{STANDARD}" section')

        for n, l, _ in body:
            for m in PROGRAM.finditer(l):
                add("C3", "Fix", rel, n, "\u2026" + l[max(0, m.start() - 20):m.end() + 70].strip() + "\u2026",
                    'Say "the workbook recommends/expects", or cite a real source')

        runnable = [(n, g) for n, g in langs if CODE.match(g)]
        if runnable and not TESTED.search(plain):
            add("C4", "Look", rel, runnable[0][0], f"{len(runnable)} runnable code block(s); no statement about testing found",
                "Add the agreed test label")

    for b, w in sorted(windows.items()):
        if "status" in w and table.get(b) == "Draft":
            rel, n, notice = w["status"]
            left = [d for d in drafts[b] if f"({d}" not in notice]
            if left:
                add("C1", "Fix", rel, n, f'Says "baseline book"; the Books page says Draft because of: {", ".join(left)}',
                    "Name the pages added since the baseline in the notice, as Book 15 does")
        if "dates" in w and w["dates"][2] and b in newest and newest[b][0] > w["dates"][2]:
            d, frel, fn = newest[b]
            add("C5", "Fix", w["dates"][0], w["line"], f'Says claims were checked through {w["dates"][2]}; newest source date is {d} ({Path(frel).name}:{fn})',
                "Use Book 02's wording: first checked on <date>; later checks are dated in the footnotes")
    return found


def main():
    ap = argparse.ArgumentParser(description="Report consistency problems. Changes nothing.")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--csv", type=Path)
    ap.add_argument("--strict", action="store_true", help="exit 1 on any Fix finding")
    a = ap.parse_args()
    found = check(a.root.resolve())
    counts = collections.Counter((f["rule"], f["result"]) for f in found)
    for (rule, kind), n in sorted(counts.items()):
        where = len({f["page"] for f in found if f["rule"] == rule and f["result"] == kind})
        print(f"{rule}  {kind:<7}{n:>5} findings on {where} pages")
    if a.csv:
        with a.csv.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, ["rule", "result", "page", "line", "found", "fix"])
            w.writeheader()
            w.writerows(found)
    return 1 if a.strict and any(f["result"] == "Fix" for f in found) else 0


if __name__ == "__main__":
    sys.exit(main())
