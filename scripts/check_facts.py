#!/usr/bin/env python3
"""Check that shared facts match their one home page (data/facts.yml).

    python scripts/check_facts.py --check              # every published page; exit 1 on a finding
    python scripts/check_facts.py --check a.md b.md    # just these files
    python scripts/check_facts.py --list               # each fact, its home and its source
    python scripts/check_facts.py --print-baseline     # a baseline line for each current finding

A few facts are written on many pages: the workbook's recommended server standard, the
gMSA name pattern and its 15-character limit, the 30-day gMSA password interval, OMB
M-26-14's retention minimum, the PowerShell and Pester versions the kits declare, and the
Temporary Access Pass limits. data/facts.yml gives each one a home page, the text the home
must still state, and the regular expressions of wrong variants found before.

For each fact the check:
  - fails when the home page is missing, its heading anchor is gone, or it no longer
    states the fact (`home_states`);
  - scans docs/**/*.md (not folders whose name starts with "_", such as _verification)
    line by line and reports each wrong variant.

A hit is skipped when the line carries `facts: ok` in an HTML comment (prose quoting a
wrong figure to correct it), when it matches the fact's `allow` patterns, or, in an old
compliance volume (docs/compliance/Vol_*.md), when a "**Superseded by" callout sits within
`superseded_window` lines of it. data/facts-baseline.txt holds known findings waiting for
their own change, one "<file> <fact> <hash>" per line; an entry that no longer matches is
reported as stale.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTS = Path("data/facts.yml")
BASELINE = Path("data/facts-baseline.txt")
OK = "facts: ok"
SUPERSEDED = re.compile(r"\*\*Superseded by\b")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*(?:\{([^}]*)\})?\s*$")


@dataclass
class Fact:
    id: str
    home: str
    anchor: str
    home_states: list[str]
    wrong: list[tuple[re.Pattern, str]]
    allow: list[re.Pattern]
    statement: str = ""
    source: str = ""


@dataclass
class Finding:
    path: str
    line: int
    fact: str
    why: str
    text: str

    @property
    def key(self) -> str:
        return hashlib.sha256(self.text.strip().encode("utf-8")).hexdigest()

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.fact}: {self.why} -- {self.text.strip()[:160]}"


def load_yaml(text: str):
    import yaml
    return yaml.safe_load(text)


def load_facts(root: Path = ROOT) -> tuple[list[Fact], int]:
    data = load_yaml((root / FACTS).read_text(encoding="utf-8"))
    window = int(data.get("superseded_window", 25))
    out = []
    for f in data["facts"]:
        home, _, anchor = f["home"].partition("#")
        out.append(Fact(
            id=f["id"], home=home, anchor=anchor,
            home_states=list(f.get("home_states") or []),
            wrong=[(re.compile(w["pattern"]), w.get("why", "")) for w in f.get("wrong") or []],
            allow=[re.compile(a) for a in f.get("allow") or []],
            statement=" ".join(str(f.get("statement", "")).split()),
            source=str(f.get("source", "")),
        ))
    return out, window


def slug(heading: str) -> str:
    """Pandoc's automatic identifier for a heading (the subset the workbook's headings use)."""
    h = re.sub(r"`|\*|_(?=\w)|\[|\]\([^)]*\)", "", heading).lower()
    h = re.sub(r"[^\w\s.-]", "", h)
    h = re.sub(r"\s+", "-", h.strip())
    return h.lstrip("0123456789.-") or "section"


def anchors(text: str) -> set[str]:
    out = set()
    fence = None
    for line in text.splitlines():
        if m := re.match(r"^\s*(`{3,}|~{3,})", line):
            fence = None if fence == m.group(1)[0] else (fence or m.group(1)[0])
            continue
        if fence:
            continue
        if m := HEADING.match(line):
            title, attrs = m.group(1), m.group(2) or ""
            ids = re.findall(r"#([\w.-]+)", attrs)
            out.update(ids or [slug(title)])
    out.update(re.findall(r"\{#([\w.-]+)", text))
    out.update(re.findall(r"\[[^\]]*\]\{#([\w.-]+)", text))
    return out


def check_homes(facts: list[Fact], root: Path = ROOT) -> list[str]:
    errors = []
    for f in facts:
        p = root / f.home
        if not p.is_file():
            errors.append(f"{FACTS.as_posix()}: {f.id}: home page {f.home} doesn't exist")
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if f.anchor and f.anchor not in anchors(text):
            errors.append(f"{f.home}: {f.id}: the home's anchor #{f.anchor} is gone")
        flat = " ".join(text.split())
        for s in f.home_states:
            if " ".join(s.split()) not in flat:
                errors.append(f"{f.home}: {f.id}: the home page no longer states \"{s}\"")
    return errors


def in_scope(path: str) -> bool:
    p = path.replace("\\", "/")
    parts = p.split("/")
    return p.startswith("docs/") and p.endswith(".md") and not any(x.startswith("_") for x in parts[:-1])


def every_file(root: Path = ROOT) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in (root / "docs").rglob("*.md")
                  if in_scope(p.relative_to(root).as_posix()))


def is_volume(path: str) -> bool:
    return re.match(r"docs/compliance/Vol_[^/]*\.md$", path) is not None


def scan_text(facts: list[Fact], path: str, text: str, window: int = 25) -> list[Finding]:
    lines = text.splitlines()
    marked = [i for i, l in enumerate(lines) if SUPERSEDED.search(l)] if is_volume(path) else []
    found = []
    for i, line in enumerate(lines):
        if OK in line:
            continue
        for f in facts:
            if any(a.search(line) for a in f.allow):
                continue
            for pat, why in f.wrong:
                if pat.search(line):
                    if any(abs(m - i) <= window for m in marked):
                        break           # an old volume, marked superseded where the book corrects it
                    found.append(Finding(path, i + 1, f.id, why, line))
                    break
    return found


def read_baseline(path: Path) -> set[tuple[str, str, str]]:
    out = set()
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                f, fact, h = line.split()
                out.add((f, fact, h.lower()))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*", help="files to check (default: every published page)")
    ap.add_argument("--check", action="store_true", help="exit 1 on a finding the baseline doesn't hold")
    ap.add_argument("--list", action="store_true", help="list each fact, its home and its source")
    ap.add_argument("--print-baseline", action="store_true", help="print a baseline line for each finding")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    facts, window = load_facts(a.root)
    if a.list:
        for f in facts:
            print(f"{f.id}\n  home:   {f.home}{'#' + f.anchor if f.anchor else ''}\n  fact:   {f.statement}\n"
                  f"  source: {f.source}\n  wrong variants: {len(f.wrong)}")
        return 0
    home_errors = check_homes(facts, a.root)
    files = [f.replace("\\", "/") for f in a.files] or every_file(a.root)
    files = [f for f in files if in_scope(f) and (a.root / f).is_file()]
    findings = [x for p in files
                for x in scan_text(facts, p, (a.root / p).read_text(encoding="utf-8", errors="replace"), window)]
    if a.print_baseline:
        for k in sorted({(x.path, x.fact, x.key) for x in findings}):
            print(*k)
        return 0
    baseline = read_baseline(a.root / BASELINE)
    held = [x for x in findings if (x.path, x.fact, x.key) in baseline]
    bad = [x for x in findings if x not in held]
    for e in home_errors:
        print(e)
    for x in findings:
        print(("[held] " if x in held else "") + str(x))
    stale = []
    if not a.files:
        stale = sorted(baseline - {(x.path, x.fact, x.key) for x in held})
        for p, fact, h in stale:
            print(f"{BASELINE.as_posix()}: entry for {p} ({fact}, {h[:12]}) no longer matches a finding; remove it")
    print(f"{len(files)} file(s), {len(facts)} fact(s): {len(home_errors)} home error(s), {len(bad)} finding(s), "
          f"{len(held)} held by the baseline" + (f", {len(stale)} stale baseline entr{'ies' if len(stale) > 1 else 'y'}"
                                                 if stale else ""), file=sys.stderr)
    return 1 if a.check and (home_errors or bad or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
