"""Render the compliance series' "Authorities Closed Here" tables from the spine.

The spine, data/federal-compliance-compliance-spine.yml, records every control
closure the compliance series claims in those tables: for each table, the page
it appears on, its caption, and one row per control (closing mechanism,
accreditation gate, authority drivers, evidence slot, FedRAMP KSIs and whether
conformance tooling alone can attest it). Each row also carries the rest of its
trace (Book 14, Chapters 03 and 04):

  authority   Source Register IDs (data/source-register.json) for the authorities
              behind the row; `drivers` stays as the label the table shows
  ksis        the FedRAMP 2026 indicators Book 13, Appendix A gives the control
              (decision WD-169), or [] when that table doesn't list the control
  objective   the SP 800-53A assessment objective the evidence speaks to, as the
              OSCAL catalog names it (cm-6_obj.d, ia-2_obj-1, ac-2.1_obj)
  method      EXAMINE, INTERVIEW or TEST (SP 800-53A)
  frequency   the evidence category in Book 14, Chapter 11's freshness table,
              which sets how often the evidence is reviewed
  evidence    the kit steps whose records support the control (optional) On each page the table sits
under a marker comment,

    <!-- authorities:TABLE-ID — generated from federal-compliance-compliance-spine.yml; do not hand-edit -->

and runs through its caption line (": ..."). This script rewrites that block.

    python scripts/render_authorities_table.py           # rewrite every table
    python scripts/render_authorities_table.py --check   # exit 1 if a page differs
    python scripts/render_authorities_table.py --coverage  # how many rows reach each link of the trace

--check also fails if a page carries a marker the spine doesn't define, or the
spine defines a table no page carries. To change a closure, edit the spine and
re-run; a hand edit to a table fails the check.

A table may name its own `columns` (keys from COLUMNS); the default is every column but
`evidence`. A row's `evidence` lists the kit steps whose records support the control, each as
`examples/<kit>/<folder>/<requirements map>#<step ID>`, and renders as links to them.

--check also checks the trace from Book 14, Appendix A to the spine and the kits:
  - every row's authority IDs are active Source Register rows and include SP 800-53; its ksis
    match Book 13, Appendix A; its objective is one of its control's assessment objectives in
    the pinned SP 800-53 Rev 5 catalog (data/oscal/sp800-53-rev5/), and its method is one of the
    three that the catalog gives that control; its frequency is a category in Chapter 11's freshness table;
  - every Appendix A row whose status is "Closed" has at least one spine row for its control
    (Appendix A defines Closed as a recorded proof; the spine is that record);
  - every `evidence` reference names a kit requirements map that exists and a step in it that
    lists the row's control or one of its enhancements;
  - every kit requirements map (examples/*/*/requirements*.json) follows
    data/schemas/kit-requirements.schema.json, and every step's `script` (the script that runs
    it and produces its evidence, relative to the kit folder) exists; the HR lifecycle kit's
    STEPS in deploy/evidence.py is held to the same rule. The schema check needs jsonschema;
    without it the script check still runs.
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
REGISTER = REPO / "data" / "source-register.json"
CHAPTER_11 = REPO / "docs" / "books" / "b14-compliance" / "11-the-authorization-package.md"
KSI_TABLE = REPO / "docs" / "books" / "b13-governance" / "appendix-a-requirements-mapping.md"
METHODS = ("EXAMINE", "INTERVIEW", "TEST")
CATALOG = REPO / "data" / "oscal" / "sp800-53-rev5" / "NIST_SP-800-53_rev5_catalog.json"
REQUIRED = ("authority", "ksis", "objective", "method", "frequency")
KIT_SCHEMA = REPO / "data" / "schemas" / "kit-requirements.schema.json"
CHECK_CONTROLS = REPO / "examples" / "drift-pipeline" / "data" / "check-controls.json"
SAMPLE_REGISTER = REPO / "examples" / "drift-pipeline" / "oscal" / "tests" / "fixtures" / "acceptances.json"
HR_STEPS = "examples/hr-lifecycle/deploy/evidence.py"
COLUMNS = [
    ("control", "Control"),
    ("title", "Title"),
    ("mechanism", "Closing mechanism (function, not product)"),
    ("gate", "Accreditation gate"),
    ("drivers", "Authority drivers"),
    ("slot", "Evidence slot"),
    ("ksis", "FedRAMP KSIs (Book 13, Appendix A)"),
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
            if key == "evidence":
                value = evidence_cell(row.get("evidence") or [])
            elif key == "ksis":
                value = ", ".join(row["ksis"]) or "—"
            else:
                value = str(row[key])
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
    return {k: list(v.get("controls", [])) for k, v in step_records(path).items()}


def step_records(path: Path) -> dict[str, dict]:
    """Step ID -> the step's record, whatever the map's shape. For the HR lifecycle kit's
    deploy/evidence.py, `nist` is read as `controls`."""
    if path.suffix == ".py":
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
            if isinstance(target, ast.Name) and target.id == "STEPS":
                return {k: dict(v, controls=list(v.get("nist", []))) for k, v in ast.literal_eval(node.value).items()}
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, dict] = {}
    for key in ("steps", "checks", "rows"):
        block = data.get(key)
        if isinstance(block, dict):
            out.update({k: v for k, v in block.items() if isinstance(v, dict)})
        elif isinstance(block, list):
            out.update({str(v.get("id") or v.get("step")): v for v in block if isinstance(v, dict)})
    return out


def kit_maps(root: Path = REPO) -> list[Path]:
    return sorted(p for p in (root / "examples").glob("*/*/requirements*.json")
                  if re.fullmatch(r"requirements(-[\w-]+)?\.json", p.name))


def kit_problems(root: Path = REPO) -> list[str]:
    """Every kit requirements map follows the shared schema, and every step names a script that exists."""
    problems: list[str] = []
    try:
        import jsonschema
        validator = jsonschema.Draft202012Validator(json.loads((root / KIT_SCHEMA.relative_to(REPO)).read_text(encoding="utf-8")))
    except ImportError:
        validator = None
    for path in kit_maps(root) + [root / HR_STEPS]:
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        kit = root / "examples" / path.relative_to(root / "examples").parts[0]
        if validator is not None and path.suffix == ".json":
            for e in sorted(validator.iter_errors(json.loads(path.read_text(encoding="utf-8"))), key=lambda e: list(map(str, e.path))):
                # A oneOf over the container shapes: drop the shape that doesn't apply, name the error inside.
                inner = [c for c in e.context if not (c.validator == "type" and not c.relative_path)] or [e]
                for err in inner:
                    problems.append(f"{rel}: {'/'.join(map(str, err.absolute_path)) or '(top)'}: {err.message}")
        for sid, step in step_records(path).items():
            script = step.get("script")
            if not script:
                problems.append(f"{rel}: step {sid} has no script (the script that runs it and produces its evidence)")
            elif not (kit / script).is_file():
                problems.append(f"{rel}: step {sid}: script {script} isn't a file in {kit.relative_to(root).as_posix()}")
    return problems


def covers(listed: list[str], control: str) -> bool:
    """A step supports a control when it lists the control or one of its enhancements."""
    return any(c == control or c.startswith(control + "(") for c in listed)


def oscal_id(control: str) -> str:
    """AC-2(1) -> ac-2.1, as the OSCAL catalog writes it."""
    return control.lower().replace("(", ".").replace(")", "")


def catalog_procedures(path: Path = CATALOG) -> dict[str, tuple[set[str], set[str]]]:
    """Each control's SP 800-53A assessment objective IDs and methods, from the pinned OSCAL catalog."""
    out: dict[str, tuple[set[str], set[str]]] = {}

    def parts(cid: str, items: list) -> None:
        for part in items or []:
            objectives, methods = out.setdefault(cid, (set(), set()))
            if part.get("name") == "assessment-objective":
                objectives.add(part["id"])
            elif part.get("name") == "assessment-method":
                methods.update(p["value"] for p in part.get("props", []) if p.get("name") == "method")
            parts(cid, part.get("parts"))

    def controls(items: list) -> None:
        for c in items or []:
            parts(c["id"], c.get("parts"))
            controls(c.get("controls"))

    for group in json.loads(path.read_text(encoding="utf-8"))["catalog"]["groups"]:
        controls(group.get("controls"))
    return out


def freshness_categories(path: Path = CHAPTER_11) -> list[str]:
    """The first column of Chapter 11's evidence freshness table."""
    out, inside = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| Evidence category |"):
            inside = True
            continue
        if inside:
            if not line.startswith("|"):
                break
            cell = line.strip("|").split("|")[0].strip()
            if cell and not set(cell) <= set("-: "):
                out.append(cell)
    return out


def ksi_table(path: Path = KSI_TABLE) -> dict[str, set[str]]:
    sys.path.insert(0, str(REPO / "scripts"))
    import check_ksi_pairs
    return check_ksi_pairs.load_table(path.read_text(encoding="utf-8")).complete


def field_problems(spine: dict, root: Path = REPO) -> list[str]:
    """The trace fields every row carries (see the module docstring)."""
    problems: list[str] = []
    register = {s["id"]: s for s in json.loads((root / REGISTER.relative_to(REPO)).read_text(encoding="utf-8"))["sources"]}
    categories = freshness_categories(root / CHAPTER_11.relative_to(REPO))
    ksis = ksi_table(root / KSI_TABLE.relative_to(REPO))
    procedures = catalog_procedures(root / CATALOG.relative_to(REPO))
    for tid, table in spine["tables"].items():
        for row in table["rows"]:
            c = row["control"]
            where = f"{SPINE_NAME}: {tid} {c}"
            missing = [f for f in REQUIRED if f not in row]
            if missing:
                problems.append(f"{where}: no {', '.join(missing)}")
                continue
            auth = row["authority"]
            if not isinstance(auth, list) or "sp-800-53" not in auth:
                problems.append(f"{where}: authority must be a list of Source Register IDs that includes sp-800-53")
            for a in auth if isinstance(auth, list) else []:
                if a not in register:
                    problems.append(f"{where}: authority {a} isn't a Source Register ID")
                elif register[a].get("status") != "active":
                    problems.append(f"{where}: authority {a} is {register[a].get('status')} in the Source Register")
            want = sorted(ksis.get(c, set()))
            if sorted(row["ksis"] or []) != want:
                problems.append(f"{where}: ksis {row['ksis']} don't match Book 13, Appendix A "
                                f"({', '.join(want) if c in ksis else 'not listed there, so []'})")
            objectives, methods = procedures.get(oscal_id(c), (set(), set()))
            if row["objective"] not in objectives:
                problems.append(f"{where}: objective {row['objective']} isn't one of {oscal_id(c)}'s assessment "
                                f"objectives in the pinned SP 800-53 Rev 5 catalog")
            if row["method"] not in METHODS:
                problems.append(f"{where}: method {row['method']} isn't EXAMINE, INTERVIEW or TEST")
            elif row["method"] not in methods:
                problems.append(f"{where}: method {row['method']} isn't one the catalog gives {oscal_id(c)} "
                                f"({', '.join(sorted(methods)) or 'none'})")
            if row["frequency"] not in categories:
                problems.append(f"{where}: frequency {row['frequency']} isn't a category in Book 14, "
                                f"Chapter 11's freshness table ({', '.join(categories)})")
    return problems


def trace_problems(spine: dict, root: Path = REPO) -> list[str]:
    problems: list[str] = field_problems(spine, root) + kit_problems(root)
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


def coverage(spine: dict, root: Path = REPO) -> list[tuple[str, int]]:
    """Rows of the spine that reach each link of Book 14's trace. A row reaches the finding link
    when the OSCAL export's check-to-control map sends a validation-kit check to its control, and
    the decision link when it also reaches findings and the sample acceptance register records a
    system-level decision (fmp-acceptances/2), which the export writes into the POA&M."""
    rows = [r for t in spine["tables"].values() for r in t["rows"]]
    cmap = json.loads((root / CHECK_CONTROLS.relative_to(REPO)).read_text(encoding="utf-8"))
    mapped = {c for v in list(cmap.get("tracks", {}).values()) + list(cmap.get("checks", {}).values()) for c in v}
    register = root / SAMPLE_REGISTER.relative_to(REPO)
    decisions = json.loads(register.read_text(encoding="utf-8")).get("decisions") if register.is_file() else None
    cache: dict[str, dict[str, dict]] = {}

    def produced(ref: str) -> bool:
        m = EVIDENCE_REF.match(ref)
        if not m or not (root / m["file"]).is_file():
            return False
        if m["file"] not in cache:
            cache[m["file"]] = step_records(root / m["file"])
        return bool(cache[m["file"]].get(m["step"], {}).get("script"))

    return [
        ("Authority (Source Register IDs)", sum(bool(r.get("authority")) for r in rows)),
        ("Control (spine rows)", len(rows)),
        ("KSIs from Book 13, Appendix A", sum(bool(r.get("ksis")) for r in rows)),
        ("Mechanism", sum(bool(r.get("mechanism")) for r in rows)),
        ("Evidence object (a kit step that would disprove the claim)", sum(bool(r.get("evidence")) for r in rows)),
        ("Evidence producer (every named step has a script)",
         sum(bool(r.get("evidence")) and all(produced(e) for e in r["evidence"]) for r in rows)),
        ("Assessment procedure (SP 800-53A objective and method)", sum(bool(r.get("objective") and r.get("method")) for r in rows)),
        ("Finding and POA&M (a validation-kit check maps to the control)", sum(r["control"] in mapped for r in rows)),
        ("Authorization decision (the POA&M carries a decision record)",
         sum(r["control"] in mapped for r in rows) if decisions else 0),
        ("Monitoring frequency (Chapter 11 category)", sum(bool(r.get("frequency")) for r in rows)),
    ]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="report differences and exit 1; change nothing")
    ap.add_argument("--coverage", action="store_true", help="print how many spine rows reach each link of the trace")
    args = ap.parse_args()
    spine = yaml.safe_load(SPINE.read_text(encoding="utf-8"))
    if args.coverage:
        for name, n in coverage(spine):
            print(f"{n:4d}  {name}")
        return 0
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
        cov = dict(coverage(spine))
        print(f"authorities: {n} tables match the spine; every Closed row in Book 14, Appendix A has a spine row; "
              f"{cov['Evidence object (a kit step that would disprove the claim)']} of {cov['Control (spine rows)']} "
              "rows name a kit step that would disprove the claim")
        return 0
    structural = [p for p in problems if "differs from the spine" not in p]
    for p in structural:
        print(f"ERROR: {p}", file=sys.stderr)
    print(f"authorities: {n} tables rendered, {len(problems) - len(structural)} rewritten")
    return 1 if structural else 0


if __name__ == "__main__":
    sys.exit(main())
