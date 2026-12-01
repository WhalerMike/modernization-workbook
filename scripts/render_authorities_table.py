"""Render the compliance series' "Authorities Closed Here" tables from the spine.

The spine, data/federal-compliance-compliance-spine.yml, records every control
closure the compliance series claims in those tables: for each table, the page
it appears on, its caption, and one row per control (closing mechanism,
accreditation gate, authority drivers, evidence slot, FedRAMP 20x KSI theme and
whether conformance tooling alone can attest it). On each page the table sits
under a marker comment,

    <!-- authorities:TABLE-ID — generated from federal-compliance-compliance-spine.yml; do not hand-edit -->

and runs through its caption line (": ..."). This script rewrites that block.

    python scripts/render_authorities_table.py           # rewrite every table
    python scripts/render_authorities_table.py --check   # exit 1 if a page differs

--check also fails if a page carries a marker the spine doesn't define, or the
spine defines a table no page carries. To change a closure, edit the spine and
re-run; a hand edit to a table fails the check.

A table may name its own `columns` (keys from COLUMNS); the default is every column but
`evidence`. A row's `evidence` lists the kit steps whose records support the control, each as
`examples/<kit>/<folder>/<requirements map>#<step ID>`, and renders as links to them.

--check also checks the trace from Book 14, Appendix A to the spine and the kits:
  - every Appendix A row whose status is "Closed" has at least one spine row for its control
    (Appendix A defines Closed as a recorded proof; the spine is that record);
  - every `evidence` reference names a kit requirements map that exists and a step in it that
    lists the row's control or one of its enhancements.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
SPINE = REPO / "data" / "federal-compliance-compliance-spine.yml"
SPINE_NAME = SPINE.name
MARKER = re.compile(r"^<!-- authorities:(?P<id>[\w-]+) .*-->$")
APPENDIX_A = REPO / "docs" / "books" / "b14-compliance" / "appendix-a-control-crosswalk.md"
APPENDIX_ROW = re.compile(r"^\| (?P<control>[A-Z]{2}-\d+(?:\(\d+\))?) \|.*\| (?P<status>Closed|Partly closed|Open) \|\s*$")
EVIDENCE_REF = re.compile(r"^(?P<file>examples/[\w.-]+/[\w.-]+/(?:requirements(?:-[\w-]+)?\.json|evidence\.py))#(?P<step>[\w.-]+)$")
GITHUB = "https://github.com/WhalerMike/modernization-workbook/blob/main/"
COLUMNS = [
    ("control", "Control"),
    ("title", "Title"),
    ("mechanism", "Closing mechanism (function, not product)"),
    ("gate", "Accreditation gate"),
    ("drivers", "Authority drivers"),
    ("slot", "Evidence slot"),
    ("ksi", "FedRAMP 20x KSI"),
    ("attestable", "Tool-attestable?"),
    ("evidence", "Evidence (kit step)"),
]
DEFAULT_COLUMNS = [k for k, _ in COLUMNS if k != "evidence"]
ANCHOR = " †"   # Closure-Necessity anchor: no alternate closure path


def evidence_cell(refs: list[str]) -> str:
    """Each kit step as a link: [hr-lifecycle smoke-joiner](https://github.com/.../evidence.py)."""
    out = []
    for ref in refs:
        file, step = ref.split("#", 1)
        out.append(f"[{file.split('/')[1]} {step}]({GITHUB}{file})")
    return "; ".join(out)


def render(table_id: str, table: dict) -> list[str]:
    heads = dict(COLUMNS)
    keys = table.get("columns") or DEFAULT_COLUMNS
    out = [f"<!-- authorities:{table_id} — generated from {SPINE_NAME}; do not hand-edit -->",
           "| " + " | ".join(heads[k] for k in keys) + " |",
           "|" + "---|" * len(keys)]
    for row in table["rows"]:
        cells = []
        for key in keys:
            value = evidence_cell(row.get("evidence") or []) if key == "evidence" else str(row[key])
            if key == "control" and row.get("anchor"):
                value += ANCHOR
            if "|" in value or "\n" in value:
                raise ValueError(f"{table_id} {row['control']}: {key} may not contain '|' or a line break")
            cells.append(value)
        out.append("| " + " | ".join(cells) + " |")
    out += ["", f": {table['caption']} {{.striped .hover}}"]
    return out


def block_end(lines: list[str], start: int, where: str) -> int:
    """Index of the caption line that closes the table starting at lines[start]."""
    i = start + 1
    while i < len(lines) and lines[i].startswith("|"):
        i += 1
    if i + 1 < len(lines) and lines[i] == "" and lines[i + 1].startswith(": "):
        return i + 1
    raise ValueError(f"{where}: table under the marker isn't followed by a blank line and a caption")


def process(spine: dict, write: bool) -> list[str]:
    problems, seen = [], set()
    tables = spine["tables"]
    for page in sorted({t["page"] for t in tables.values()}):
        path = REPO / page
        raw = path.read_bytes()
        crlf = b"\r\n" in raw
        lines = raw.decode("utf-8").replace("\r\n", "\n").split("\n")
        i, changed = 0, False
        while i < len(lines):
            m = MARKER.match(lines[i])
            if not m:
                i += 1
                continue
            tid = m.group("id")
            if tid not in tables or tables[tid]["page"] != page:
                problems.append(f"{page}:{i + 1}: marker authorities:{tid} isn't a table the spine places on this page")
                i += 1
                continue
            seen.add(tid)
            end = block_end(lines, i, f"{page}:{i + 1}")
            new = render(tid, tables[tid])
            if lines[i:end + 1] != new:
                changed = True
                problems.append(f"{page}:{i + 1}: authorities:{tid} differs from the spine")
                lines[i:end + 1] = new
            i += len(new)
        if changed and write:
            text = "\n".join(lines)
            path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    for tid, t in tables.items():
        if tid not in seen:
            problems.append(f"{t['page']}: no marker for spine table authorities:{tid}")
    # Pages outside the spine must not carry a marker either.
    for path in sorted((REPO / "docs").rglob("*.md")):
        rel = path.relative_to(REPO).as_posix()
        if rel in {t["page"] for t in tables.values()}:
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if MARKER.match(line.rstrip("\r")):
                problems.append(f"{rel}:{n}: marker on a page the spine doesn't list")
    return problems


# ----------------------------------------------------------------- the trace

def appendix_rows(path: Path = APPENDIX_A) -> list[tuple[int, str, str]]:
    """(line, control, status) for each control row of Book 14, Appendix A."""
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if m := APPENDIX_ROW.match(line):
            out.append((n, m.group("control"), m.group("status")))
    return out


def kit_steps(path: Path) -> dict[str, list[str]]:
    """Step ID -> controls, from a kit's requirements map. The maps come in several shapes: steps or
    checks as an object keyed by ID, steps or rows as a list with an `id` or `step`, and the HR
    lifecycle kit's STEPS dictionary in deploy/evidence.py (controls under `nist`)."""
    if path.suffix == ".py":
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
            if isinstance(target, ast.Name) and target.id == "STEPS":
                return {k: list(v.get("nist", [])) for k, v in ast.literal_eval(node.value).items()}
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, list[str]] = {}
    for key in ("steps", "checks", "rows"):
        block = data.get(key)
        if isinstance(block, dict):
            out.update({k: list(v.get("controls", [])) for k, v in block.items() if isinstance(v, dict)})
        elif isinstance(block, list):
            out.update({str(v.get("id") or v.get("step")): list(v.get("controls", [])) for v in block})
    return out


def covers(listed: list[str], control: str) -> bool:
    """A step supports a control when it lists the control or one of its enhancements."""
    return any(c == control or c.startswith(control + "(") for c in listed)


def trace_problems(spine: dict, root: Path = REPO) -> list[str]:
    problems: list[str] = []
    in_spine = {r["control"] for t in spine["tables"].values() for r in t["rows"]}
    appendix = root / APPENDIX_A.relative_to(REPO)
    rel = appendix.relative_to(root).as_posix()
    for n, control, status in appendix_rows(appendix):
        if status == "Closed" and control not in in_spine:
            problems.append(f"{rel}:{n}: {control} is marked Closed but the spine has no row for it; "
                            "record its mechanism and kit evidence in the spine, or mark it Partly closed")
    cache: dict[str, dict[str, list[str]]] = {}
    for tid, table in spine["tables"].items():
        for row in table["rows"]:
            for ref in row.get("evidence") or []:
                where = f"{SPINE_NAME}: {tid} {row['control']}: evidence {ref}"
                m = EVIDENCE_REF.match(ref)
                if not m:
                    problems.append(f"{where}: not examples/<kit>/<folder>/<requirements map>#<step>")
                    continue
                if m["file"] not in cache:
                    f = root / m["file"]
                    cache[m["file"]] = kit_steps(f) if f.is_file() else {}
                steps = cache[m["file"]]
                if m["step"] not in steps:
                    problems.append(f"{where}: no such step in {m['file']}")
                elif not covers(steps[m["step"]], row["control"]):
                    problems.append(f"{where}: the step lists {', '.join(steps[m['step']]) or 'no controls'}, "
                                    f"not {row['control']}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="report differences and exit 1; change nothing")
    args = ap.parse_args()
    spine = yaml.safe_load(SPINE.read_text(encoding="utf-8"))
    problems = process(spine, write=not args.check)
    trace = trace_problems(spine)
    problems += trace
    n = len(spine["tables"])
    if args.check:
        for p in problems:
            print(f"ERROR: {p}", file=sys.stderr)
        if problems:
            print(f"{len(problems)} problem(s); edit {SPINE.relative_to(REPO).as_posix()} and run "
                  "scripts/render_authorities_table.py", file=sys.stderr)
            return 1
        print(f"authorities: {n} tables match the spine; every Closed row in Book 14, Appendix A has a spine row")
        return 0
    structural = [p for p in problems if "differs from the spine" not in p]
    for p in structural:
        print(f"ERROR: {p}", file=sys.stderr)
    print(f"authorities: {n} tables rendered, {len(problems) - len(structural)} rewritten")
    return 1 if structural else 0


if __name__ == "__main__":
    sys.exit(main())
