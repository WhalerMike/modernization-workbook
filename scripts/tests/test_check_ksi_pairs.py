"""Tests for scripts/check_ksi_pairs.py: control-to-KSI pairings follow Book 13, Appendix A."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_ksi_pairs as k  # noqa: E402

APPENDIX = """\
| Control | Title | What it asks | NIST | FedRAMP | Indicators | Carried in | Other books |
|---|---|---|---|---|---|---|---|
| CM-3 | Configuration Change Control | ... | M H | C D | KSI-CMT-LMC, CMT-RMV, CMT-RVP, CMT-VTD | Ch 04 | — |
| CA-5 | Plan of Action and Milestones | ... | L M H | none listed | none | Ch 09 | — |
| CA-7 | Continuous Monitoring | ... | L M H | B C D | KSI-MLA-EVC | Ch 01 | — |
| CA-7(4) | Risk Monitoring | ... | L M H | B C D | KSI-CMT-LMC, SCR-MIT, SVC-EIS | Ch 06 | — |
| AC-2 | Account Management | ... | L M H | B C D | KSI-IAM-APM, IAM-JIT, IAM-SNU, IAM-SUS | Ch 05 | — |
| AC-2(3) | Disable Accounts | ... | M H | C D | KSI-IAM-AAM, IAM-JIT, IAM-SUS | — | — |
| IA-5 | Authenticator Management | ... | L M H | B C D | KSI-IAM-APM | — | — |

KSI-IAM-AAM, *Automating Account Management*, lists AC-2(2), AC-2(3), AC-2(13) and AC-6(7) among its related controls but not AC-2(1); the indicator that cites AC-2(1) is KSI-IAM-JIT. IA-5's only exact indicator is KSI-IAM-APM; KSI-IAM-SNU, *Securing Non-User Authentication*, cites IA-5(2), AC-2, AC-6(5) and IA-3, which is why the service account pages pair IA-5 evidence with it for certificates.
"""


class TableTest(unittest.TestCase):
    def setUp(self):
        self.t = k.load_table(APPENDIX)

    def test_reads_the_indicator_column_and_expands_short_forms(self):
        self.assertEqual(self.t.complete["CM-3"], {"KSI-CMT-LMC", "KSI-CMT-RMV", "KSI-CMT-RVP", "KSI-CMT-VTD"})
        self.assertEqual(self.t.complete["CA-5"], set())
        self.assertEqual(self.t.complete["AC-2(3)"], {"KSI-IAM-AAM", "KSI-IAM-JIT", "KSI-IAM-SUS"})

    def test_prose_adds_pairs_without_completing_a_control(self):
        self.assertIn("KSI-IAM-AAM", self.t.allowed("AC-2(13)"))
        self.assertNotIn("AC-2(13)", self.t.complete)
        self.assertIn("KSI-IAM-SNU", self.t.allowed("IA-5"))       # "pair IA-5 evidence with it"
        self.assertNotIn("KSI-IAM-AAM", self.t.allowed("AC-2"))

    def test_the_real_appendix_parses(self):
        t = k.load_table((k.ROOT / k.SOURCE).read_text(encoding="utf-8"))
        self.assertGreater(len(t.complete), 50)
        self.assertNotIn("KSI-IAM-AAM", t.allowed("AC-2"))
        self.assertEqual(t.complete["CA-7"], {"KSI-MLA-EVC"})
        self.assertIn("KSI-CMT-LMC", t.complete["CA-7(4)"])
        self.assertIn("KSI-IAM-AAM", t.allowed("AC-2(2)"))
        # The rows for the controls the guides and kits cite (FedRAMP's list, read Nov 28, 2026).
        self.assertIn("KSI-MLA-LET", t.complete["AU-2"])
        self.assertIn("KSI-MLA-LET", t.complete["SI-4(4)"])
        self.assertNotIn("KSI-MLA-LET", t.complete["SI-4"])
        self.assertEqual(t.complete["SA-11"], {"KSI-SCR-MIT"})
        self.assertEqual(t.complete["AC-16"], set())


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.t = k.load_table(APPENDIX)

    def scan(self, text, md=True):
        return [f for f in k.scan_text(self.t, "x.md", text, md) if f.verified]

    def test_plain_ac2_with_aam_is_a_mismatch(self):
        found = self.scan("| AC-2 | The removal change records | KSI-IAM-AAM |\n")
        self.assertEqual([f.bad for f in found], [["KSI-IAM-AAM"]])

    def test_the_enhancement_beside_it_passes(self):
        self.assertEqual(self.scan("| AC-2; AC-2(3) | disabled | KSI-IAM-SNU; KSI-IAM-AAM |\n"), [])
        self.assertEqual(self.scan("| AC-2(2), (3) and (13) | KSI-IAM-AAM |\n"), [])

    def test_ca7_with_lmc_is_a_mismatch_and_ca7_4_passes(self):
        self.assertEqual(len(self.scan("| CA-5, CA-7 | KSI-CMT-LMC |\n")), 1)
        self.assertEqual(self.scan("| CA-7(4) | KSI-CMT-LMC |\n"), [])

    def test_unknown_control_is_unverified_not_an_error(self):
        found = k.scan_text(self.t, "x.md", "| AC-2, PS-4 | KSI-IAM-AAM |\n", True)
        self.assertEqual(len(found), 1)
        self.assertFalse(found[0].verified)

    def test_code_comments_front_matter_and_negation_are_skipped(self):
        text = ("---\ntitle: AC-2 KSI-IAM-AAM\n---\n```\nAC-2 KSI-IAM-AAM\n```\n<!-- AC-2 KSI-IAM-AAM -->\n"
                "Book 13 doesn't pair AC-2 with KSI-IAM-AAM.\n| AC-2 | KSI-IAM-AAM | <!-- ksi-pairs: ignore --> |\n")
        self.assertEqual(self.scan(text), [])

    def test_deck_rows_are_one_group(self):
        js = '    ["AC-2", "KSI-IAM-AAM", "Workflows; reviews"],\n'
        self.assertEqual(len(self.scan(js, md=False)), 1)

    def test_json_rows(self):
        data = {"steps": {"a": {"controls": ["AC-2"], "ksis": ["KSI-IAM-AAM"]},
                          "b": {"controls": ["AC-2", "AC-2(3)"], "ksis": ["KSI-IAM-AAM"]}}}
        found = k.scan_data(self.t, "r.json", data, json.dumps(data, indent=1))
        self.assertEqual([f.text.split(":")[0] for f in found], ["a"])

    def test_a_spine_row_names_one_control(self):
        data = {"tables": {"t": {"rows": [{"control": "AC-2", "ksis": ["KSI-IAM-AAM"]},
                                          {"control": "AC-2(3)", "ksis": ["KSI-IAM-AAM"]}]}}}
        found = k.scan_data(self.t, "s.yml", data, json.dumps(data, indent=1))
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].controls, ["AC-2"])


class MainTest(unittest.TestCase):
    def test_baseline_holds_a_mismatch_and_a_stale_entry_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / k.SOURCE).parent.mkdir(parents=True)
            (root / k.SOURCE).write_text(APPENDIX, encoding="utf-8")
            (root / "docs" / "p.md").write_text("| AC-2 | KSI-IAM-AAM |\n", encoding="utf-8")
            (root / "data").mkdir()
            self.assertEqual(k.main(["--check", "--root", str(root)]), 1)
            f = k.scan_file(k.load_table(APPENDIX), "docs/p.md", root)[0]
            (root / k.BASELINE).write_text(f"docs/p.md {f.key}\n", encoding="utf-8")
            self.assertEqual(k.main(["--check", "--root", str(root)]), 0)
            (root / "docs" / "p.md").write_text("| AC-2(3) | KSI-IAM-AAM |\n", encoding="utf-8")
            self.assertEqual(k.main(["--check", "--root", str(root)]), 1)    # stale entry

    def test_scope(self):
        self.assertTrue(k.in_scope("docs/books/b14-compliance/appendix-i-x.md"))
        self.assertFalse(k.in_scope(k.SOURCE.as_posix()))
        self.assertFalse(k.in_scope("docs/books/b19-developer-workbook/_verification/10.md"))
        self.assertTrue(k.in_scope("examples/drift-pipeline/deploy/requirements.json"))
        # Book 02's non-person-identity kit splits its map by chapter: requirements-ch11.json and so on.
        self.assertTrue(k.in_scope("examples/non-person-identity/config/requirements-ch11.json"))
        self.assertIn("examples/non-person-identity/config/requirements-ch12.json", k.every_file())
        self.assertFalse(k.in_scope("examples/non-person-identity/config/requirementsX.json"))
        self.assertTrue(k.in_scope("presentations/b02-identity-technical/build.js"))
        self.assertFalse(k.in_scope("examples/drift-pipeline/README.md"))


if __name__ == "__main__":
    unittest.main()
