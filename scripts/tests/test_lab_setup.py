"""The generated lab setup (data/lab-setup.yml, scripts/generate_labs.py): one source for the text at the
top of every lab, the edition taken from each kit's #Requires line, and no hand-written copies."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "source_watch"))

import generate_labs as gl  # noqa: E402
import review_gate  # noqa: E402

DATA = gl.setup_data()


def lab(**kw) -> dict:
    out = {"folder": "demo-code\\demo", "edition": "7", "run": "demo-01", "code": "docs/training/demo/index.md#get-the-code",
           "data": "The data's date is `-AsOf`, which stays the same, so every run's results match this page."}
    out.update(kw)
    return out


class KitEditions(unittest.TestCase):
    def test_edition_is_the_kits_own_requires_line(self):
        for key, kit in DATA["kits"].items():
            with self.subTest(kit=key):
                self.assertNotEqual("requires" in kit, "edition" in kit, "a kit names its #Requires file or, with none, its shell")
                if "requires" in kit:
                    m = gl.REQUIRES.search((ROOT / kit["requires"]).read_text(encoding="utf-8-sig"))
                    self.assertIsNotNone(m, kit["requires"])
                    self.assertEqual(gl.kit_edition(kit), "7" if int(m.group(1)) >= 7 else "5.1")

    def test_a_kit_without_requires_has_no_powershell_edition_to_contradict(self):
        for key, kit in DATA["kits"].items():
            if "edition" not in kit:
                continue
            folder = ROOT / "examples" / key.split("/")[-1]
            declared = [f for f in folder.rglob("*.ps*1") if "fixtures" not in f.parts
                        and gl.REQUIRES.search(f.read_text(encoding="utf-8-sig", errors="replace"))]
            self.assertEqual(declared, [], f"{key} has #Requires lines: name one as `requires`, not `edition`")

    def test_on_premises_kits_run_in_windows_powershell(self):
        # The workbook's rule: Graph and Azure kits are PowerShell 7; AD, DNS, DHCP and PKI kits 5.1.
        for key in ("start-kit", "attribute-driven-migration-code/ad-retirement-evidence",
                    "attribute-driven-migration-code/validation-kit"):
            self.assertEqual(gl.kit_edition(DATA["kits"][key]), "5.1", key)
        self.assertEqual(gl.kit_edition(DATA["kits"]["azure-security-code/azure-security"]), "7")


class SetupText(unittest.TestCase):
    def test_powershell_7_lab(self):
        t = gl.setup_text("docs/training/demo/01-x.md", "1", lab())
        self.assertTrue(t.startswith("Every step runs in PowerShell 7, so you can follow it top to bottom in one window. "
                                     "Open **PowerShell 7** from the Start menu, then go to the kit's folder, "
                                     "where you unzipped it under [Get the code](index.md#get-the-code):"))
        self.assertIn("Set-Location C:\\FMWLabs\\demo-code\\demo\n", t)
        self.assertIn('$Run = "C:\\FMWLabs\\results\\demo-01\\lab1\\$(Get-Date -AsUTC -Format \'yyyy-MM-ddTHHmmssZ\')"\n'
                      "New-Item -ItemType Directory -Path $Run -Force | Out-Null\n$Run\n", t)
        self.assertIn("C:\\FMWLabs\\results\\demo-01\\lab1\\<run>\n", t)
        self.assertIn("The run's date is only the folder's name. The data's date is `-AsOf`", t)
        self.assertIn("Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/demo-code/demo`, then type `pwsh` to start PowerShell 7", t)

    def test_windows_powershell_lab_has_no_powershell_7_only_syntax(self):
        t = gl.setup_text("docs/training/demo/01-x.md", "1", lab(edition="5.1"))
        self.assertTrue(t.startswith("Every step runs in Windows PowerShell 5.1,"))
        self.assertIn("Open **Windows PowerShell** from the Start menu", t)
        self.assertIn("$((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHHmmssZ'))", t)
        self.assertNotIn("-AsUTC", t)                 # Get-Date -AsUTC is PowerShell 7.1 and later
        self.assertNotIn("PowerShell 7", t)
        self.assertIn("type `powershell` to start Windows PowerShell", t)

    def test_either_edition_and_options(self):
        t = gl.setup_text("docs/training/demo/01-x.md", "2", lab(edition="5.1", ps7="same", gitbash=False, date=False))
        self.assertTrue(t.startswith("Every step runs in Windows PowerShell 5.1 or PowerShell 7, and prints the output shown here in either"))
        self.assertIn("\\lab2\\", t)
        self.assertNotIn("Prefer Git Bash", t)
        self.assertNotIn("The run's date", t)

    def test_custom_git_bash_paragraph(self):
        t = gl.setup_text("docs/training/demo/01-x.md", "1", lab(gitbash="Go to the folder with {cd}, make the run folder with {mkrun}, and every step runs the same there."))
        self.assertIn("Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/demo-code/demo`, make the run folder with "
                      "`Run=/c/FMWLabs/results/demo-01/lab1/$(date -u +%Y-%m-%dT%H%M%SZ); mkdir -p \"$Run\"`, and every step runs the same there. "
                      "In a clone of the repository, use the `examples` folder of the same name.", t)

    def test_link_to_get_the_code_on_the_same_page(self):
        t = gl.setup_text("docs/training/demo.md", "1", lab(code="docs/training/demo.md#get-the-code"))
        self.assertIn("[Get the code](#get-the-code)", t)

    def test_closing_check(self):
        t = gl.setup_text("docs/x.md", "1", lab(), close=True)
        self.assertTrue(t.startswith("Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. "
                                     "List every run you've made of this lab:"))
        self.assertIn("Get-ChildItem C:\\FMWLabs\\results\\demo-01\\lab1 -Name", t)
        self.assertTrue(t.endswith("```text\n<run>\n```\n"))

    def test_closing_check_after_the_tests_and_its_own_note(self):
        t = gl.setup_text("docs/x.md", "1", lab(close_tests=True, close_note="this lab writes nothing into the kit's folder"), close=True)
        self.assertTrue(t.startswith("**Expected result:** `FailedCount` 0. Nothing to clean up: this lab writes nothing into the kit's folder. "))


class Blocks(unittest.TestCase):
    PAGE = "\n".join(["## Lab 1: fixtures, no tenant", "",
                      gl.SETUP_BEGIN.format("lab-1"), "", "stale text", "", "```powershell", "Set-Location C:\\old", "```", "",
                      "<!-- capture:begin 01-1 (generated by scripts/kit_captures.py; not part of the reviewed page) -->", "",
                      "![capture](captures/01-1.png)", "", "<!-- capture:end -->", "",
                      gl.SETUP_END, "", "1. **Step one:**", "", "   ```powershell", "   Get-Thing", "   ```", ""])

    def setUp(self):
        self.data = {"kits": {"k": {"folder": "demo-code\\demo", "edition": "7", "code": "docs/training/demo/index.md#get-the-code",
                                    "data": "The fixtures don't change, so every run's results match this page."}},
                     "labs": {"docs/training/demo/01-x.md": {1: {"kit": "k", "run": "demo-01"}}}}

    def test_rewrite_keeps_the_capture_after_its_command(self):
        out = gl.lab_setup(self.PAGE, "docs/training/demo/01-x.md", self.data)
        self.assertNotIn("stale text", out)
        self.assertIn("```powershell\nSet-Location C:\\FMWLabs\\demo-code\\demo\n```\n\n<!-- capture:begin 01-1", out)
        self.assertIn("<!-- capture:end -->\n\nThen make this run's results folder.", out)
        self.assertEqual(gl.lab_setup(out, "docs/training/demo/01-x.md", self.data), out)   # stable

    def test_command_list_includes_the_setup_and_goes_before_it(self):
        out = gl.lab_commands(gl.lab_setup(self.PAGE, "docs/training/demo/01-x.md", self.data))
        listed = out.index("<!-- labs:begin lab-1-commands")
        self.assertLess(listed, out.index("<!-- lab-setup:begin lab-1"))   # not inside the setup block
        block = out[listed:out.index("<!-- labs:end -->")]
        self.assertIn("Set-Location C:\\FMWLabs\\demo-code\\demo", block)
        self.assertIn("New-Item -ItemType Directory -Path $Run -Force | Out-Null", block)
        self.assertIn("# Step 1: Step one\nGet-Thing", block)

    def test_closing_check_inside_a_numbered_step_keeps_its_indentation(self):
        page = "\n".join(["## Lab 1: fixtures, no tenant", "", "1. **List your runs.**", "",
                          "   " + gl.SETUP_BEGIN.format("lab-1-close"), "", "   stale", "",
                          "   ```powershell", "   Get-ChildItem C:\\old -Name", "   ```", "",
                          "   <!-- capture:begin 01-9 (generated by scripts/kit_captures.py; not part of the reviewed page) -->", "",
                          "   ![capture](captures/01-9.png)", "", "   <!-- capture:end -->", "",
                          "   " + gl.SETUP_END, "", "## Lab 2", ""])
        out = gl.lab_setup(page, "docs/training/demo/01-x.md", self.data)
        self.assertNotIn("stale", out)
        self.assertIn("\n   Nothing to clean up: the kit's folder is as you unzipped it", out)
        self.assertIn("   ```powershell\n   Get-ChildItem C:\\FMWLabs\\results\\demo-01\\lab1 -Name\n   ```\n\n   <!-- capture:begin 01-9", out)
        self.assertIn("   ```text\n   <run>\n   ```\n\n   <!-- lab-setup:end -->\n", out)
        self.assertEqual(gl.lab_setup(out, "docs/training/demo/01-x.md", self.data), out)   # stable
        # The review gate leaves the indented block out too.
        other = out.replace("the kit's folder is as you unzipped it", "something else")
        self.assertNotEqual(out, other)
        self.assertEqual(review_gate.body_sha256(out), review_gate.body_sha256(other))
        # The command list keeps its command under its step.
        self.assertIn("# Step 1: List your runs\nGet-ChildItem C:\\FMWLabs\\results\\demo-01\\lab1 -Name", gl.lab_commands(out))

    def test_review_gate_leaves_the_setup_out(self):
        out = gl.lab_setup(self.PAGE, "docs/training/demo/01-x.md", self.data)
        other = out.replace("The fixtures don't change", "Something else")
        self.assertNotEqual(out, other)
        self.assertEqual(review_gate.body_sha256(out), review_gate.body_sha256(other))


class Repository(unittest.TestCase):
    def test_every_entry_has_a_block_and_every_block_an_entry(self):
        for page, nums in DATA["labs"].items():
            text = (ROOT / page).read_text(encoding="utf-8")
            keys = {m.group(2) for m in gl.SETUP.finditer(text)}
            for n in nums:
                self.assertIn(f"lab-{n}", keys, page)
            for m in gl.SETUP.finditer(text):
                self.assertIn(int(m.group(3)), nums, f"{page}: {m.group(2)}")
        for p in (ROOT / "docs").rglob("*.md"):
            if "lab-setup:begin" in p.read_text(encoding="utf-8"):
                self.assertIn(p.relative_to(ROOT).as_posix(), DATA["labs"])

    def test_pages_match_the_data(self):
        for page in DATA["labs"]:
            text = (ROOT / page).read_bytes().decode("utf-8")
            self.assertEqual(gl.lab_setup(text, page, DATA), text, f"{page}: run python scripts/generate_labs.py")

    def test_no_hand_written_copies(self):
        self.assertEqual(gl.hand_copies(), [])

    def test_hand_copy_is_caught(self):
        text = "Then make this run's results folder. Its name is the date and time you start."
        self.assertTrue(any(re.search(p, text, re.M) for p in gl.HAND_COPIES))
        closing = "6. Nothing to clean up: the kit's folder is unchanged. List every run you've made of this lab:"
        self.assertTrue(any(re.search(p, closing, re.M) for p in gl.HAND_COPIES))
        ksi = gl.KSI_EXPLAINER.read_text(encoding="utf-8").strip()
        self.assertTrue(any(re.search(p, f"Intro.\n\n{ksi}\n\nNext.", re.M) for p in gl.HAND_COPIES))

    def test_ksi_include_resolves(self):
        for p in (ROOT / "docs" / "training").rglob("*.md"):
            for m in re.finditer(r"\{\{< include ([^ ]*_ksi-explainer\.md) >\}\}", p.read_text(encoding="utf-8")):
                self.assertEqual((p.parent / m.group(1)).resolve(), gl.KSI_EXPLAINER.resolve(), p)


if __name__ == "__main__":
    unittest.main()
