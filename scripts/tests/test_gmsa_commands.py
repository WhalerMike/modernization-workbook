"""Every gMSA create command a page shows matches the workbook's recommended managed service account standard.

The standard's settings (docs/books/guides/msa-request-pack.md#msa-standard-settings) recommend that a
gMSA be created in a named OU, with AES256 only, a 30-day password interval stated at creation, and a
retriever group. Pages show the create command in many places (the standard, the service accounts
guide, the learning path's labs, the kits' deploy pages, the vendor setup guide), each with its own
account names. This test reads every PowerShell block on every page and fails on a gMSA create that
leaves one of those settings out, so a copy can't drift from the recommendation.

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FENCE = re.compile(r"^( *)```powershell\n(.*?)^\1```", re.S | re.M)
# A setting the recommended standard names, and how a create command shows it.
REQUIRED = {
    "-Path (the standard's OU)": re.compile(r"\s-Path\s"),
    "-KerberosEncryptionType AES256": re.compile(r"\s-KerberosEncryptionType\s+AES256\b"),
    "-ManagedPasswordIntervalInDays 30": re.compile(r"\s-ManagedPasswordIntervalInDays\s+30\b"),
    "-PrincipalsAllowedToRetrieveManagedPassword": re.compile(r"\s-PrincipalsAllowedToRetrieveManagedPassword\s"),
}


def gmsa_creates(text: str) -> list[str]:
    """The New-ADServiceAccount lines in a page's PowerShell blocks that create a gMSA (not a dMSA),
    with backtick continuations joined."""
    out = []
    for m in FENCE.finditer(text):
        block = re.sub(r"`\r?\n\s*", " ", m.group(2))
        for line in block.splitlines():
            line = line.strip()
            if line.startswith("New-ADServiceAccount") and "-CreateDelegatedServiceAccount" not in line:
                out.append(line)
    return out


class GmsaCommands(unittest.TestCase):
    def test_every_gmsa_create_follows_the_standard(self):
        problems = []
        pages = [p for p in (ROOT / "docs").rglob("*.md") if "_verification" not in p.parts]
        for page in sorted(pages):
            for line in gmsa_creates(page.read_text(encoding="utf-8")):
                missing = [name for name, rx in REQUIRED.items() if not rx.search(" " + line)]
                if missing:
                    problems.append(f"{page.relative_to(ROOT).as_posix()}: {line[:90]}... lacks {', '.join(missing)}")
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_the_check_finds_a_create_that_breaks_the_standard(self):
        page = "```powershell\nNew-ADServiceAccount -Name gmsa-app -DNSHostName gmsa-app.contoso.example `\n  -PrincipalsAllowedToRetrieveManagedPassword DL-gMSA-app-Hosts\n```\n"
        (line,) = gmsa_creates(page)
        missing = [name for name, rx in REQUIRED.items() if not rx.search(" " + line)]
        self.assertEqual(missing, ["-Path (the standard's OU)", "-KerberosEncryptionType AES256", "-ManagedPasswordIntervalInDays 30"])

    def test_a_dmsa_create_is_not_held_to_the_gmsa_settings(self):
        page = "```powershell\nNew-ADServiceAccount -Name dmsa-app -DNSHostName dmsa-app.contoso.example -CreateDelegatedServiceAccount -KerberosEncryptionType AES256\n```\n"
        self.assertEqual(gmsa_creates(page), [])


if __name__ == "__main__":
    unittest.main()
