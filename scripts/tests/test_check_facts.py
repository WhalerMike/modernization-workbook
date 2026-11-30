"""Tests for scripts/check_facts.py: shared facts match their home page (data/facts.yml)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_facts as c  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def scan(text: str, path: str = "docs/books/b99-test/01-page.md", window: int = 25):
    facts, _ = c.load_facts(ROOT)
    return c.scan_text(facts, path, text, window)


class RepositoryTest(unittest.TestCase):
    def test_every_fact_has_a_home_that_still_states_it(self):
        facts, _ = c.load_facts(ROOT)
        self.assertGreaterEqual({f.id for f in facts}, {
            "server-standard", "gmsa-name", "gmsa-password-interval", "m-26-14-retention",
            "powershell-graph-kits", "pester-5-5", "temporary-access-pass"})
        self.assertEqual(c.check_homes(facts, ROOT), [])

    def test_the_repository_passes(self):
        self.assertEqual(c.main(["--check", "--root", str(ROOT)]), 0)


class WrongVariantTest(unittest.TestCase):
    def facts_found(self, text, **kw):
        return [f.fact for f in scan(text, **kw)]

    def test_server_standard_as_the_programs_rule(self):
        self.assertEqual(self.facts_found("The program's Windows Server baseline: Windows Server 2019 is the minimum."),
                         ["server-standard"])
        self.assertEqual(self.facts_found("The program's baseline is Windows Server 2019 at minimum *(program assumption)*."),
                         ["server-standard"])
        self.assertEqual(self.facts_found("Under the workbook's recommended server standard, Windows Server 2019 at minimum."), [])

    def test_server_dates(self):
        self.assertEqual(self.facts_found("Windows Server 2016's end of support is January 13, 2027."), ["server-standard"])
        self.assertEqual(self.facts_found("Windows Server 2016's end of support is January 12, 2027."), [])
        self.assertEqual(self.facts_found("Windows Server 2019 end of support January 9, 2029."), [])

    def test_gmsa_name_and_interval(self):
        self.assertEqual(self.facts_found("New-ADServiceAccount -Name <gMSAName> -DNSHostName x"), ["gmsa-name"])
        self.assertEqual(self.facts_found("Install-ADServiceAccount -Identity <gmsa-name>"), [])
        self.assertEqual(self.facts_found("A gMSA name must be 20 characters or fewer."), ["gmsa-name"])
        self.assertEqual(self.facts_found("`gmsa-<app>`, 15 characters or fewer before the `$`"), [])
        self.assertEqual(self.facts_found("New-ADServiceAccount -Name gmsa-app -ManagedPasswordIntervalInDays 60"),
                         ["gmsa-password-interval"])
        self.assertEqual(self.facts_found("New-ADServiceAccount -Name gmsa-app -ManagedPasswordIntervalInDays 30"), [])

    def test_m_26_14_retention(self):
        wrong = "OMB M-26-14 sets an EL1 floor of 12 months of active storage plus 18 months of cold storage."
        self.assertEqual(self.facts_found(wrong), ["m-26-14-retention"])
        right = ("M-26-14 rescinded M-21-31, whose tiers named DNS records with 12 months of active and "
                 "18 months of cold retention.")
        self.assertEqual(self.facts_found(right), [])
        self.assertEqual(self.facts_found(wrong + " <!-- facts: ok, quoted to correct it -->"), [])
        refuted = "| M-26-14 sets 12 months of active storage | Those were M-21-31's figures and tiers. |"
        self.assertEqual(self.facts_found(refuted), [])

    def test_powershell_and_pester(self):
        self.assertEqual(self.facts_found("You need PowerShell 7 with the SqlServer module."), ["powershell-graph-kits"])
        self.assertEqual(self.facts_found("You need PowerShell 7.1 or later with the SqlServer module."), [])
        self.assertEqual(self.facts_found("**PowerShell 7 or later** is the runtime."), ["powershell-graph-kits"])
        self.assertEqual(self.facts_found("Install-Module Pester -Scope CurrentUser"), ["pester-5-5"])
        self.assertEqual(self.facts_found("Install-Module Pester -MinimumVersion 5.5.0 -Scope CurrentUser"), [])
        self.assertEqual(self.facts_found("You need Pester 5.0 or later."), ["pester-5-5"])

    def test_temporary_access_pass(self):
        self.assertEqual(self.facts_found("A Temporary Access Pass lifetime from 5 to 43,200 minutes."),
                         ["temporary-access-pass"])
        self.assertEqual(self.facts_found("A Temporary Access Pass takes a lifetime from 10 to 10,080 minutes."),
                         ["temporary-access-pass"])
        self.assertEqual(self.facts_found("A Temporary Access Pass can live from 10 minutes to 14 days."),
                         ["temporary-access-pass"])
        self.assertEqual(self.facts_found("A Temporary Access Pass can live from 10 minutes to 30 days (default one hour)."), [])
        self.assertEqual(self.facts_found("The pass's lifetime, 10 to 43,200 minutes."), [])


class SupersededVolumeTest(unittest.TestCase):
    WRONG = "**OMB M-26-14.** It sets 12 months of active storage plus 18 months of cold storage."
    CALLOUT = "::: {.aan-important}\n**Superseded by Book 12.** M-26-14 sets 6 months searchable.\n:::"

    def test_a_marked_volume_passes(self):
        text = self.WRONG + "\n:::\n\n" + self.CALLOUT + "\n"
        self.assertEqual(scan(text, "docs/compliance/Vol_III_Book_06_SIEM_XDR_Detection.md"), [])

    def test_an_unmarked_volume_fails(self):
        self.assertEqual([f.fact for f in scan(self.WRONG, "docs/compliance/Vol_III_Book_06_SIEM_XDR_Detection.md")],
                         ["m-26-14-retention"])

    def test_the_callout_only_excuses_volumes(self):
        text = self.WRONG + "\n" + self.CALLOUT + "\n"
        self.assertEqual([f.fact for f in scan(text, "docs/books/b12-security-operations/01-x.md")], ["m-26-14-retention"])

    def test_a_callout_far_away_doesnt_excuse(self):
        text = self.WRONG + "\n" + "\n" * 40 + self.CALLOUT + "\n"
        self.assertEqual(len(scan(text, "docs/compliance/Vol_III_Book_06_SIEM_XDR_Detection.md")), 1)

    def test_the_real_volumes_are_marked(self):
        for name in ("Vol_III_Book_06_SIEM_XDR_Detection.md", "Vol_III_Book_02_Vulnerability_Management.md"):
            p = ROOT / "docs/compliance" / name
            text = p.read_text(encoding="utf-8")
            path = f"docs/compliance/{name}"
            self.assertTrue(scan(text, path, window=0), f"{name}: the wrong statement should still be there")
            self.assertEqual(scan(text, path), [], f"{name}: its superseded callout should excuse it")


class HomeTest(unittest.TestCase):
    def test_a_missing_statement_and_anchor_fail(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "data").mkdir()
            (root / "docs").mkdir()
            (root / "data/facts.yml").write_text(
                "facts:\n  - id: f\n    home: docs/home.md#the-standard\n    home_states: ['Windows Server 2019 as the minimum']\n"
                "    wrong:\n      - pattern: 'Windows Server 2012 is the minimum'\n        why: no\n", encoding="utf-8")
            (root / "docs/home.md").write_text("# Title\n\n## The standard\n\nWindows Server 2019 as the minimum.\n",
                                               encoding="utf-8")
            (root / "docs/page.md").write_text("Here Windows Server 2012 is the minimum.\n", encoding="utf-8")
            facts, _ = c.load_facts(root)
            self.assertEqual(c.check_homes(facts, root), [])
            self.assertEqual(c.main(["--check", "--root", str(root)]), 1)
            (root / "data/facts-baseline.txt").write_text(
                "docs/page.md f " + c.Finding("docs/page.md", 1, "f", "", "Here Windows Server 2012 is the minimum.").key
                + "\n", encoding="utf-8")
            self.assertEqual(c.main(["--check", "--root", str(root)]), 0)
            (root / "docs/home.md").write_text("# Title\n\n## Another heading\n\nNothing.\n", encoding="utf-8")
            errors = c.check_homes(facts, root)
            self.assertEqual(len(errors), 2)

    def test_slug_matches_pandoc_for_the_homes(self):
        self.assertEqual(c.slug("The workbook's server standard"), "the-workbooks-server-standard")
        self.assertEqual(c.slug("OMB M-26-14: logging and network visibility"), "omb-m-26-14-logging-and-network-visibility")


if __name__ == "__main__":
    unittest.main()
