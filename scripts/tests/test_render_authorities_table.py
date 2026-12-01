"""Tests for scripts/render_authorities_table.py: the trace from Book 14, Appendix A to the spine and the kits."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render_authorities_table as r  # noqa: E402

APPENDIX = """\
| Control | Title | NIST SP 800-53B | FedRAMP 2026 class | Workbook chapter | Status (design) |
|---|---|---|---|---|---|
| AC-2 | Account Management | L M H | B C D | [B03 Ch08](x.md) | Closed |
| AC-2(3) | Disable Accounts | M H | C D | [B03 Ch08](x.md) | Closed |
| AC-2(4) | Automated Audit Actions | M H | C D | [B04 Ch10](x.md) | Partly closed |
| AT-2 | Literacy Training and Awareness | L M H | B C D | — | Open |
"""

KIT_JSON = {"steps": {"LEAVER": {"title": "Leaver", "controls": ["AC-2", "AC-2(3)"], "ksis": []},
                      "OTHER": {"title": "Other", "controls": ["CM-6"], "ksis": []}}}
KIT_LIST = {"rows": [{"id": "R-1", "controls": ["AC-2"], "ksis": []}]}
KIT_PY = 'STEPS: dict = {\n    "smoke-leaver": {"gate": "G6", "nist": ["PS-4", "AC-2(3)"], "ksi": []},\n}\n'


def spine(*rows):
    return {"tables": {"t": {"page": "p.md", "caption": "c", "rows": list(rows)}}}


def row(control, *evidence):
    out = {"control": control, "title": "x", "mechanism": "m", "gate": "g", "drivers": "d", "slot": "Identity",
           "ksi": "KSI-IAM", "attestable": "No"}
    if evidence:
        out["evidence"] = list(evidence)
    return out


class TraceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        a = self.root / r.APPENDIX_A.relative_to(r.REPO)
        a.parent.mkdir(parents=True)
        a.write_text(APPENDIX, encoding="utf-8")
        for rel, body in (("examples/kit/config/requirements.json", json.dumps(KIT_JSON)),
                          ("examples/drift/deploy/requirements.json", json.dumps(KIT_LIST)),
                          ("examples/hr/deploy/evidence.py", KIT_PY)):
            p = self.root / rel
            p.parent.mkdir(parents=True)
            p.write_text(body, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_appendix_rows_read_every_status(self):
        rows = r.appendix_rows(self.root / r.APPENDIX_A.relative_to(r.REPO))
        self.assertEqual([(c, s) for _, c, s in rows],
                         [("AC-2", "Closed"), ("AC-2(3)", "Closed"), ("AC-2(4)", "Partly closed"), ("AT-2", "Open")])

    def test_a_closed_row_without_a_spine_row_fails(self):
        problems = r.trace_problems(spine(row("AC-2")), self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("AC-2(3) is marked Closed", problems[0])

    def test_partly_closed_and_open_rows_need_no_spine_row(self):
        self.assertEqual(r.trace_problems(spine(row("AC-2"), row("AC-2(3)")), self.root), [])

    def test_evidence_resolves_in_each_map_shape(self):
        s = spine(row("AC-2", "examples/kit/config/requirements.json#LEAVER", "examples/drift/deploy/requirements.json#R-1"),
                  row("AC-2(3)", "examples/hr/deploy/evidence.py#smoke-leaver"))
        self.assertEqual(r.trace_problems(s, self.root), [])

    def test_a_step_listing_an_enhancement_supports_the_base_control(self):
        self.assertTrue(r.covers(["IA-2(1)", "AC-3"], "IA-2"))
        self.assertFalse(r.covers(["IA-2"], "IA-2(1)"))
        self.assertFalse(r.covers(["AC-20"], "AC-2"))

    def test_bad_evidence_references_fail(self):
        s = spine(row("AC-2"), row("AC-2(3)", "examples/kit/config/requirements.json#OTHER",
                                   "examples/kit/config/requirements.json#MISSING",
                                   "examples/none/config/requirements.json#LEAVER",
                                   "docs/somewhere.md#LEAVER"))
        problems = r.trace_problems(s, self.root)
        self.assertEqual(len(problems), 4, problems)
        self.assertIn("lists CM-6, not AC-2(3)", problems[0])
        self.assertIn("no such step", problems[1])
        self.assertIn("no such step", problems[2])
        self.assertIn("not examples/", problems[3])

    def test_a_table_can_choose_its_columns(self):
        t = {"caption": "c", "columns": ["control", "evidence"],
             "rows": [row("AC-2", "examples/kit/config/requirements.json#LEAVER")]}
        out = r.render("t", t)
        self.assertEqual(out[1], "| Control | Evidence (kit step) |")
        self.assertIn("[kit LEAVER](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/kit/config/requirements.json)", out[3])
        self.assertNotIn("Evidence (kit step)", r.render("t", dict(t, columns=None))[1])

    def test_the_real_spine_and_appendix_pass(self):
        import yaml
        real = yaml.safe_load(r.SPINE.read_text(encoding="utf-8"))
        self.assertEqual(r.trace_problems(real), [])


if __name__ == "__main__":
    unittest.main()
