"""Tests for scripts/render_authorities_table.py: the trace from Book 14, Appendix A to the spine and the kits."""
import json
import shutil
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
KSI_TABLE = """\
| Control | Title | What it asks, in short | NIST SP 800-53B | FedRAMP 2026 | Indicators | Carried in | Other books |
|---|---|---|---|---|---|---|---|
| AC-2 | Account Management | ... | L M H | B C D | KSI-IAM-APM, IAM-JIT | Ch 05 | — |
| AC-2(3) | Disable Accounts | ... | M H | C D | KSI-IAM-AAM | — | — |
"""
CHAPTER_11 = """\
### Evidence freshness

| Evidence category | What goes stale | Review |
|---|---|---|
| Identity | Conditional Access policies | Quarterly |
| Telemetry | Detection rules | Quarterly |

Next paragraph.
"""
REGISTER = {"sources": [{"id": "sp-800-53", "status": "active"}, {"id": "m-22-09", "status": "active"},
                        {"id": "old-memo", "status": "retired"}]}
KIT_JSON = {"_comment": "c", "steps": {
    "LEAVER": {"title": "Leaver", "controls": ["AC-2", "AC-2(3)"], "ksis": [], "script": "Invoke-Kit.ps1"},
    "OTHER": {"title": "Other", "controls": ["CM-6"], "ksis": [], "script": "Invoke-Kit.ps1"}}}
KIT_LIST = {"_comment": "c", "rows": [{"id": "R-1", "controls": ["AC-2"], "ksis": [], "script": "deploy/evidence.py"}]}
HR_PY = 'STEPS: dict = {\n    "smoke-leaver": {"script": "deploy/smoke_test.py", "gate": "G6", "nist": ["PS-4", "AC-2(3)"], "ksi": []},\n}\n'
CATALOG = {"catalog": {"groups": [{"id": "ac", "controls": [{"id": "ac-2", "parts": [
    {"name": "assessment-objective", "id": "ac-2_obj", "parts": [
        {"name": "assessment-objective", "id": "ac-2_obj.a", "parts": [
            {"name": "assessment-objective", "id": "ac-2_obj.a-1"}]},
        {"name": "assessment-objective", "id": "ac-2_obj.f"}]},
    {"name": "assessment-method", "id": "ac-2_asm-examine", "props": [{"name": "method", "value": "EXAMINE"}]},
    {"name": "assessment-method", "id": "ac-2_asm-test", "props": [{"name": "method", "value": "TEST"}]}],
    "controls": [{"id": "ac-2.3", "parts": [
        {"name": "assessment-objective", "id": "ac-2.3_obj", "parts": [
            {"name": "assessment-objective", "id": "ac-2.3_obj.b"}]},
        {"name": "assessment-method", "id": "ac-2.3_asm-test", "props": [{"name": "method", "value": "TEST"}]}]}]}]},
    {"id": "sc", "controls": [{"id": "sc-21", "parts": [
        {"name": "assessment-objective", "id": "sc-21_obj"},
        {"name": "assessment-method", "id": "sc-21_asm-test", "props": [{"name": "method", "value": "TEST"}]}]}]}]}}
CHECKS = {"schema": "fmp-check-controls/1", "tracks": {"HR": ["AC-2"]}, "checks": {}}


def spine(*rows):
    return {"tables": {"t": {"page": "p.md", "caption": "c", "rows": list(rows)}}}


def row(control, *evidence, **fields):
    out = {"control": control, "title": "x", "mechanism": "m", "gate": "g", "drivers": "d", "slot": "Identity",
           "ksis": {"AC-2": ["KSI-IAM-APM", "KSI-IAM-JIT"], "AC-2(3)": ["KSI-IAM-AAM"]}.get(control, []),
           "attestable": "No", "authority": ["sp-800-53"], "objective": r.oscal_id(control) + "_obj",
           "method": "TEST", "frequency": "Identity"}
    if evidence:
        out["evidence"] = list(evidence)
    out.update(fields)
    return out


class TraceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        files = {
            r.APPENDIX_A: APPENDIX, r.KSI_TABLE: KSI_TABLE, r.CHAPTER_11: CHAPTER_11,
            r.REGISTER: json.dumps(REGISTER), r.CATALOG: json.dumps(CATALOG), r.CHECK_CONTROLS: json.dumps(CHECKS),
            r.KIT_SCHEMA: r.KIT_SCHEMA.read_text(encoding="utf-8"),
            r.REPO / "examples/kit/config/requirements.json": json.dumps(KIT_JSON),
            r.REPO / "examples/kit/Invoke-Kit.ps1": "# kit",
            r.REPO / "examples/drift/deploy/requirements.json": json.dumps(KIT_LIST),
            r.REPO / "examples/drift/deploy/evidence.py": "# evidence",
            r.REPO / r.HR_STEPS: HR_PY,
            r.REPO / "examples/hr-lifecycle/deploy/smoke_test.py": "# smoke",
        }
        for path, body in files.items():
            p = self.root / path.relative_to(r.REPO)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def problems(self, *rows):
        return r.trace_problems(spine(*rows), self.root)

    def test_appendix_rows_read_every_status(self):
        rows = r.appendix_rows(self.root / r.APPENDIX_A.relative_to(r.REPO))
        self.assertEqual([(c, s) for _, c, s in rows],
                         [("AC-2", "Closed"), ("AC-2(3)", "Closed"), ("AC-2(4)", "Partly closed"), ("AT-2", "Open")])

    def test_a_closed_row_without_a_spine_row_fails(self):
        problems = self.problems(row("AC-2"))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("AC-2(3) is marked Closed", problems[0])

    def test_partly_closed_and_open_rows_need_no_spine_row(self):
        self.assertEqual(self.problems(row("AC-2"), row("AC-2(3)")), [])

    def test_evidence_resolves_in_each_map_shape(self):
        self.assertEqual(self.problems(
            row("AC-2", "examples/kit/config/requirements.json#LEAVER", "examples/drift/deploy/requirements.json#R-1"),
            row("AC-2(3)", "examples/hr-lifecycle/deploy/evidence.py#smoke-leaver")), [])

    def test_a_step_listing_an_enhancement_supports_the_base_control(self):
        self.assertTrue(r.covers(["IA-2(1)", "AC-3"], "IA-2"))
        self.assertFalse(r.covers(["IA-2"], "IA-2(1)"))
        self.assertFalse(r.covers(["AC-20"], "AC-2"))

    def test_bad_evidence_references_fail(self):
        problems = self.problems(row("AC-2"), row("AC-2(3)", "examples/kit/config/requirements.json#OTHER",
                                                  "examples/kit/config/requirements.json#MISSING",
                                                  "examples/none/config/requirements.json#LEAVER",
                                                  "docs/somewhere.md#LEAVER"))
        self.assertEqual(len(problems), 4, problems)
        self.assertIn("lists CM-6, not AC-2(3)", problems[0])
        self.assertIn("no such step", problems[1])
        self.assertIn("no such step", problems[2])
        self.assertIn("not examples/", problems[3])

    def test_trace_fields_are_checked(self):
        problems = self.problems(
            row("AC-2", authority=["sp-800-53", "nope", "old-memo"], ksis=["KSI-IAM-APM"],
                objective="ac-3_obj.a", method="LOOK", frequency="Monthly"),
            row("AC-2(3)", authority=["m-22-09"]))
        text = "\n".join(problems)
        for want in ("authority nope isn't a Source Register ID", "authority old-memo is retired",
                     "don't match Book 13, Appendix A (KSI-IAM-APM, KSI-IAM-JIT)", "objective ac-3_obj.a isn't one of ac-2's assessment objectives",
                     "method LOOK", "frequency Monthly isn't a category", "(Identity, Telemetry)",
                     "AC-2(3): authority must be a list of Source Register IDs that includes sp-800-53"):
            self.assertIn(want, text)
        self.assertEqual(len(problems), 7, problems)

    def test_objectives_come_from_the_catalog(self):
        for good in ("ac-2_obj", "ac-2_obj.f", "ac-2_obj.a-1"):
            self.assertEqual(self.problems(row("AC-2", objective=good), row("AC-2(3)")), [], good)
        self.assertEqual(self.problems(row("AC-2"), row("AC-2(3)", objective="ac-2.3_obj.b")), [])
        # Well formed, but not in the catalog: the pinned catalog is the check, not the ID's shape.
        p = self.problems(row("AC-2", objective="ac-2_obj.z"), row("AC-2(3)"))
        self.assertEqual(len(p), 1, p)
        self.assertIn("objective ac-2_obj.z isn't one of ac-2's assessment objectives", p[0])

    def test_the_method_must_be_one_the_catalog_gives_the_control(self):
        self.assertEqual(self.problems(row("AC-2", method="EXAMINE"), row("AC-2(3)")), [])
        p = self.problems(row("AC-2", method="INTERVIEW"), row("AC-2(3)"))
        self.assertEqual(len(p), 1, p)
        self.assertIn("method INTERVIEW isn't one the catalog gives ac-2 (EXAMINE, TEST)", p[0])

    def test_the_pinned_catalog_reads(self):
        procedures = r.catalog_procedures()
        objectives, methods = procedures["au-6"]
        self.assertIn("au-6_obj.a", objectives)
        self.assertNotIn("TEST", methods)

    def test_a_control_outside_book_13s_table_carries_no_ksis(self):
        p = self.problems(row("AC-2"), row("AC-2(3)"), row("SC-21", ksis=["KSI-CNA-RNT"]))
        self.assertEqual(len(p), 1, p)
        self.assertIn("not listed there, so []", p[0])
        self.assertEqual(self.problems(row("AC-2"), row("AC-2(3)"), row("SC-21")), [])

    def test_a_missing_field_is_named(self):
        bare = row("AC-2(3)")
        del bare["objective"], bare["frequency"]
        self.assertIn("no objective, frequency", "\n".join(self.problems(row("AC-2"), bare)))

    def test_kit_maps_follow_the_schema_and_name_real_scripts(self):
        self.assertEqual(r.kit_problems(self.root), [])
        broken = dict(KIT_JSON, steps={"A": {"controls": ["AC-2"], "script": "gone.ps1"},
                                       "B": {"controls": ["not-a-control"], "script": "Invoke-Kit.ps1"},
                                       "C": {"controls": ["AC-2"]}})
        (self.root / "examples/kit/config/requirements.json").write_text(json.dumps(broken), encoding="utf-8")
        (self.root / r.HR_STEPS).write_text(HR_PY.replace('"script": "deploy/smoke_test.py", ', ""), encoding="utf-8")
        text = "\n".join(r.kit_problems(self.root))
        self.assertIn("step A: script gone.ps1 isn't a file in examples/kit", text)
        self.assertIn("step C has no script", text)
        self.assertIn("steps/B/controls/0: 'not-a-control' does not match", text)
        self.assertIn("evidence.py: step smoke-leaver has no script", text)

    def test_coverage_counts_each_link(self):
        cov = dict(r.coverage(spine(row("AC-2", "examples/kit/config/requirements.json#LEAVER"), row("AC-2(3)")), self.root))
        self.assertEqual(cov["Control (spine rows)"], 2)
        self.assertEqual(cov["Evidence object (a kit step that would disprove the claim)"], 1)
        self.assertEqual(cov["Evidence producer (every named step has a script)"], 1)
        self.assertEqual(cov["Finding and POA&M (a validation-kit check maps to the control)"], 1)
        self.assertEqual(cov["KSIs from Book 13, Appendix A"], 2)
        self.assertEqual(cov["Authorization decision (the POA&M carries a decision record)"], 0)
        reg = self.root / r.SAMPLE_REGISTER.relative_to(r.REPO)
        reg.parent.mkdir(parents=True, exist_ok=True)
        reg.write_text(json.dumps({"schema": "fmp-acceptances/2", "decisions": [{"ref": "AD-1"}], "acceptances": []}), encoding="utf-8")
        cov = dict(r.coverage(spine(row("AC-2"), row("AC-2(3)")), self.root))
        self.assertEqual(cov["Authorization decision (the POA&M carries a decision record)"], 1)

    def test_a_table_can_choose_its_columns(self):
        t = {"caption": "c", "columns": ["control", "evidence"],
             "rows": [row("AC-2", "examples/kit/config/requirements.json#LEAVER")]}
        out = r.render("t", t)
        self.assertEqual(out[1], "| Control | Evidence (kit step) |")
        self.assertIn("[kit LEAVER](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/kit/config/requirements.json)", out[3])
        default = r.render("t", dict(t, columns=None))
        self.assertNotIn("Evidence (kit step)", default[1])
        self.assertIn("| KSI-IAM-APM, KSI-IAM-JIT |", default[3])
        self.assertIn("| — |", r.render("t", {"caption": "c", "rows": [row("SC-21")]})[3])

    def test_the_real_spine_appendix_and_kits_pass(self):
        import yaml
        real = yaml.safe_load(r.SPINE.read_text(encoding="utf-8"))
        self.assertEqual(r.trace_problems(real), [])


if __name__ == "__main__":
    unittest.main()
