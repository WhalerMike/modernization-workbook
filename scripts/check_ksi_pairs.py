#!/usr/bin/env python3
"""Check that every control-to-KSI pairing matches Book 13, Appendix A (stdlib only).

    python scripts/check_ksi_pairs.py --check              # every scanned file; exit 1 on a mismatch
    python scripts/check_ksi_pairs.py --check a.md b.json  # just these files
    python scripts/check_ksi_pairs.py --unverified         # also list pairings the table can't judge

Book 13, Appendix A (docs/books/b13-governance/appendix-a-requirements-mapping.md) is the
workbook's one control-to-indicator table (decision WD-169). Its Indicators column lists the
FedRAMP 2026 Key Security Indicators whose related controls include each control, so for any
control in that table it is the complete list. The appendix's prose also names a few
controls outside the table that an indicator cites ("KSI-IAM-AAM, *Automating Account
Management*, lists AC-2(2), AC-2(3), AC-2(13) and AC-6(7) among its related controls"); those
add allowed pairs without making the control's list complete.

A pairing is a group of controls and KSIs that a file sets side by side:
  - a markdown table row, or one sentence of prose, a list item or a deck line;
  - a JSON or YAML object with a `controls` list (or one `control`) and a `ksi`/`ksis` list or string.
In a group, each KSI must be one Book 13 gives at least one of the group's controls. When it
isn't, and every control in the group is in the table, that's a mismatch (an error). When some
control in the group isn't in the table, the pairing is unverified (reported with
--unverified, never an error).

Scanned: docs/**/*.md (not Book 13, Appendix A itself), examples/*/*/requirements*.json,
data/*.yml, presentations/*/build.js, slides.js and narration.json. Fenced code, HTML comments
and front matter are skipped. A sentence that says a pairing does not hold ("not", "n't",
"no indicator", "none") is skipped, so prose that corrects a pairing isn't itself flagged. A
line holding `ksi-pairs: ignore` (in an HTML or JS comment) is skipped too.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("docs/books/b13-governance/appendix-a-requirements-mapping.md")
BASELINE = Path("data/ksi-pairs-baseline.txt")

FAMILIES = "AC|AT|AU|CA|CM|CP|IA|IR|MA|MP|PE|PL|PM|PS|PT|RA|SA|SC|SI|SR"
THEMES = "AFR|CED|CMT|CNA|IAM|INR|MLA|PIY|RPL|SCR|SVC"
# AC-2, AC-2(3), AC-2 (3), and the shorthand that follows one: "AC-2(2), (3) and (13)".
CONTROL = re.compile(rf"(?<![A-Za-z0-9-])({FAMILIES})-(\d{{1,2}})(?:\s?\((\d{{1,2}})\))?(?![\d-])(?!'s enhancement| enhancement)")
MORE_ENH = re.compile(r"^(?:\s*(?:,|and|or|,\s*and)\s*\((\d{1,2})\))")
KSI = re.compile(rf"(?<![A-Za-z0-9-])KSI-({THEMES})-([A-Z]{{3}})(?![A-Za-z0-9-])")
SHORT = re.compile(rf"(?<![A-Za-z0-9-])({THEMES})-([A-Z]{{3}})(?![A-Za-z0-9-])")
# A KSI (or a list of them) followed by the controls it's for: "KSI-IAM-AAM (AC-2(3))", "KSI-IAM-JIT (AC-2(1), PS-4)"
ATTRIBUTED = re.compile(rf"(KSI-(?:{THEMES})-[A-Z]{{3}}(?:\s*(?:,|and)\s*(?:KSI-)?(?:{THEMES})-[A-Z]{{3}})*)"
                        r"\s*\(((?:[^()]|\([^()]*\))*)\)")
NEGATION =re.compile(r"\bnot\b|n't\b|\bno indicator|\bnone\b|\bno KSI|\bwithout\b|\binstead of\b|\brather than\b|\bnor\b",
                      re.I)
IGNORE = "ksi-pairs: ignore"
DECK_ROW = re.compile(r"""["'`]\s*,\s*["'`]""")    # a deck table row: an array of cell strings
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z*_\[(\"'])")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
COMMENT = re.compile(r"<!--.*?-->", re.S)
FRONT = re.compile(r"\A---[ \t]*\r?\n.*?\r?\n---[ \t]*\r?\n", re.S)
PROSE_CITES = re.compile(rf"(KSI-(?:{THEMES})-[A-Z]{{3}}), \*[^*]+\*, (?:lists|cites) (.+?)(?: among its related controls|, which|\.(?:\s|$))")
# "... cites IA-5(2), AC-2, AC-6(5) and IA-3, which is why the service account pages pair IA-5 evidence with it"
PROSE_PAIRS = re.compile(rf"(KSI-(?:{THEMES})-[A-Z]{{3}}), \*[^*]+\*, cites [^.]*?which is why [^.]*?pair "
                         rf"((?:{FAMILIES})-\d{{1,2}}(?:\(\d{{1,2}}\))?) evidence with it")


def controls_in(text: str) -> list[str]:
    out: list[str] = []
    for m in CONTROL.finditer(text):
        fam, num, enh = m.groups()
        base = f"{fam}-{int(num)}"
        out.append(f"{base}({int(enh)})" if enh else base)
        rest = text[m.end():]
        while enh and (n := MORE_ENH.match(rest)):
            out.append(f"{base}({int(n.group(1))})")
            rest = rest[n.end():]
    return out


def ksis_in(text: str) -> list[str]:
    """Full KSI IDs, and the short form (CMT-RMV) that follows a full one in the same text."""
    out: list[str] = []
    first = KSI.search(text)
    if not first:
        return out
    for m in KSI.finditer(text):
        out.append(f"KSI-{m.group(1)}-{m.group(2)}")
    for m in SHORT.finditer(text, first.end()):
        if text[max(0, m.start() - 4):m.start()] != "KSI-":
            out.append(f"KSI-{m.group(1)}-{m.group(2)}")
    return list(dict.fromkeys(out))


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


@dataclass
class Table:
    complete: dict[str, set[str]]     # control -> every KSI Book 13 gives it (the table)
    extra: dict[str, set[str]]        # control -> KSIs the prose adds (not a complete list)

    def allowed(self, control: str) -> set[str]:
        return self.complete.get(control, set()) | self.extra.get(control, set())


def load_table(text: str) -> Table:
    complete: dict[str, set[str]] = {}
    extra: dict[str, set[str]] = {}
    ci = ki = None
    for line in text.splitlines():
        if not line.startswith("|"):
            ci = ki = None
            for m in PROSE_CITES.finditer(line):
                for c in controls_in(m.group(2)):
                    extra.setdefault(c, set()).add(m.group(1))
            for m in PROSE_PAIRS.finditer(line):
                extra.setdefault(m.group(2), set()).add(m.group(1))
            continue
        cells = split_row(line)
        if cells and cells[0] == "Control" and "Indicators" in cells:
            ci, ki = 0, cells.index("Indicators")
            continue
        if ci is None or set(line) <= set("|-: "):
            continue
        ctl = controls_in(cells[ci])
        if len(ctl) != 1 or ki >= len(cells):
            continue
        complete[ctl[0]] = set(ksis_in(cells[ki]))
    return Table(complete, extra)


@dataclass
class Finding:
    path: str
    line: int
    controls: list[str]
    ksis: list[str]
    bad: list[str]
    verified: bool
    text: str

    @property
    def key(self) -> str:
        return hashlib.sha256(self.text.strip().encode("utf-8")).hexdigest()

    def __str__(self) -> str:
        kind = "mismatch" if self.verified else "unverified"
        return (f"{self.path}:{self.line}: {kind}: {', '.join(self.bad)} with {', '.join(self.controls)}"
                f" -- {self.text[:160]}")


def judge(table: Table, path: str, line: int, controls: list[str], ksis: list[str], text: str) -> Finding | None:
    controls = list(dict.fromkeys(controls))
    if not controls or not ksis:
        return None
    allowed = set().union(*(table.allowed(c) for c in controls))
    bad = [k for k in ksis if k not in allowed]
    if not bad:
        return None
    verified = all(c in table.complete for c in controls)
    return Finding(path, line, controls, ksis, bad, verified, text.strip())


# ----------------------------------------------------------------- scanning

def text_groups(text: str, markdown: bool) -> list[tuple[int, str]]:
    """(line number, segment) for each table row or sentence that could hold a pairing."""
    out: list[tuple[int, str]] = []
    if markdown:
        if m := FRONT.match(text):
            text = "\n" * m.group(0).count("\n") + text[m.end():]
        text = COMMENT.sub(lambda m: m.group(0) if IGNORE in m.group(0) else "\n" * m.group(0).count("\n"), text)
    fence = None
    for n, line in enumerate(text.splitlines(), 1):
        if markdown and (f := FENCE.match(line)):
            mark = f.group(1)[0]
            fence = None if fence == mark else (fence or mark)
            continue
        if fence or IGNORE in line or "KSI-" not in line:
            continue
        if line.lstrip().startswith("|") or not markdown:
            out.append((n, line))          # a table row, or a deck source line (one slide row or bullet)
        else:
            out.extend((n, s) for s in SENTENCE.split(line))
    return out


def judge_segment(table: Table, path: str, n: int, seg: str) -> list[Finding]:
    """One group, except a KSI named with its own controls, "KSI-IAM-AAM (AC-2(3))", is judged on those."""
    out: list[Finding] = []
    explicit: set[str] = set()
    for m in ATTRIBUTED.finditer(seg):
        ctl = controls_in(m.group(2))
        if not ctl:
            continue
        ks = ksis_in("KSI-" + m.group(1)[4:]) if m.group(1).startswith("KSI-") else []
        explicit.update(ks)
        if f := judge(table, path, n, ctl, ks, seg):
            out.append(f)
    rest = [k for k in ksis_in(seg) if k not in explicit]
    if f := judge(table, path, n, controls_in(seg), rest, seg):
        out.append(f)
    return out


def scan_text(table: Table, path: str, text: str, markdown: bool) -> list[Finding]:
    found = []
    for n, seg in text_groups(text, markdown):
        if not seg.lstrip().startswith("|") and NEGATION.search(seg) and not DECK_ROW.search(seg):
            continue
        found.extend(judge_segment(table, path, n, seg))
    return found


def as_list(v) -> list[str]:
    if isinstance(v, str):
        return [v]
    if isinstance(v, list):
        return [x for x in v if isinstance(x, str)]
    return []


def scan_data(table: Table, path: str, data, raw: str) -> list[Finding]:
    """Objects with a controls list and a ksi(s) list; strings are read as prose."""
    found: list[Finding] = []
    lines = raw.splitlines()

    def line_of(needle: str) -> int:
        for i, l in enumerate(lines, 1):
            if needle in l:
                return i
        return 0

    def walk(o, key: str = "") -> None:
        if isinstance(o, dict):
            ctl = as_list(o.get("controls", o.get("control")))   # a spine row names one `control`
            ks = as_list(o.get("ksis", o.get("ksi")))
            if ctl and ks:
                c = [x for s in ctl for x in controls_in(s)]
                k = [x for s in ks for x in ksis_in(s)]
                label = str(o.get("id") or o.get("step") or key)
                f = judge(table, path, line_of(f'"{label}"') or line_of(label), c, k, f"{label}: {ctl} / {ks}")
                if f:
                    found.append(f)
            for k2, v in o.items():
                if k2 not in ("controls", "control", "ksis", "ksi", "_comment"):
                    walk(v, str(k2))
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
        elif isinstance(o, str) and "KSI-" in o:
            for seg in SENTENCE.split(o):
                if NEGATION.search(seg):
                    continue
                f = judge(table, path, line_of(seg[:40]), controls_in(seg), ksis_in(seg), seg)
                if f:
                    found.append(f)

    walk(data)
    return found


def in_scope(path: str) -> bool:
    p = path.replace("\\", "/")
    parts = p.split("/")
    if p == SOURCE.as_posix() or any(x.startswith("_") for x in parts[:-1]):
        return False
    if p.startswith("docs/") and p.endswith(".md"):
        return True
    if len(parts) == 4 and parts[0] == "examples" and re.fullmatch(r"requirements(-[\w-]+)?\.json", parts[3]):
        return True
    if len(parts) == 2 and parts[0] == "data" and p.endswith((".yml", ".yaml")):
        return True
    return len(parts) == 3 and parts[0] == "presentations" and parts[2] in ("build.js", "slides.js", "narration.json")


def every_file(root: Path = ROOT) -> list[str]:
    pats = ["docs/**/*.md", "examples/*/*/requirements*.json", "data/*.yml", "data/*.yaml",
            "presentations/*/build.js", "presentations/*/slides.js", "presentations/*/narration.json"]
    out = {p.relative_to(root).as_posix() for pat in pats for p in root.glob(pat)}
    return sorted(p for p in out if in_scope(p))


def scan_file(table: Table, path: str, root: Path = ROOT) -> list[Finding]:
    raw = (root / path).read_text(encoding="utf-8", errors="replace")
    if "KSI-" not in raw:
        return []
    if path.endswith(".json"):
        try:
            data = json.loads(raw)
        except ValueError:
            return scan_text(table, path, raw, False)
        return scan_data(table, path, data, raw)
    if path.endswith((".yml", ".yaml")):
        try:
            import yaml
            return scan_data(table, path, yaml.safe_load(raw), raw)
        except ImportError:
            return scan_text(table, path, raw, False)
    return scan_text(table, path, raw, path.endswith(".md"))


def read_baseline(path: Path) -> set[tuple[str, str]]:
    out = set()
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                f, h = line.rsplit(None, 1)
                out.add((f, h.lower()))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*", help="files to check (default: every scanned file)")
    ap.add_argument("--check", action="store_true", help="exit 1 on a mismatch the baseline doesn't hold")
    ap.add_argument("--unverified", action="store_true", help="also list pairings the table can't judge")
    ap.add_argument("--print-baseline", action="store_true",
                    help="print a '<file> <hash>' line for each mismatch (to hold one for review)")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    table = load_table((a.root / SOURCE).read_text(encoding="utf-8"))
    baseline = read_baseline(a.root / BASELINE)
    files = [f.replace("\\", "/") for f in a.files] or every_file(a.root)
    files = [f for f in files if in_scope(f) and (a.root / f).exists()]
    findings = [f for p in files for f in scan_file(table, p, a.root)]
    bad = [f for f in findings if f.verified and (f.path, f.key) not in baseline]
    held = [f for f in findings if f.verified and (f.path, f.key) in baseline]
    if a.print_baseline:
        for k in sorted({(f.path, f.key) for f in findings if f.verified}):
            print(*k)
        return 0
    for f in findings:
        if (f.verified and f not in held) or a.unverified:
            print(("[held] " if f in held else "") + str(f))
    stale = []
    if not a.files:
        stale = sorted(baseline - {(f.path, f.key) for f in held})
        for p, h in stale:
            print(f"{BASELINE.as_posix()}: entry for {p} ({h[:12]}) no longer matches a mismatch; remove it")
    print(f"{len(files)} file(s), {len(table.complete)} controls in Book 13, Appendix A: "
          f"{len(bad)} mismatch(es), {len(held)} held by the baseline, "
          f"{len(findings) - len(bad) - len(held)} unverified"
          + (f", {len(stale)} stale baseline entr{'ies' if len(stale) > 1 else 'y'}" if stale else ""), file=sys.stderr)
    return 1 if a.check and (bad or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
