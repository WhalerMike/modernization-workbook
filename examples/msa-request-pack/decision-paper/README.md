# Decision papers on managed service accounts

> **Status: template.** Two neutral decision papers for an agency's working group. Nothing in it has been decided or run in a test domain. Every name in it is an example.

## Forest readiness: before the first gMSA

`forest-readiness-paper.docx` comes first. It puts eight decisions about the Active Directory forest to the working group before anything is built:

1. Who creates the KDS root key, and when? (Recommended: one key, made early by a Tier 0 administrator as a change, only if none exists.)
2. What are the OUs called, and where do they sit? (Recommended: four dedicated OUs: service accounts, holding, host groups and Tier 0.)
3. Who may create a gMSA? (Recommended: a delegated group with only the gMSA create right, on one OU; dMSAs stay with Domain Admins.)
4. What is the password interval? (Recommended: 30 days, written out at creation; it can't be changed later.)
5. Which encryption types may a gMSA use? (Recommended: AES256 only, with recorded exceptions.)
6. gMSAs now, and dMSAs when? (Recommended: gMSAs now; dMSAs once domain controllers and hosts run Windows Server 2025.)
7. Where do the Tier 0 service accounts live? (Recommended: a separate Tier 0 OU, the same decision as the change paper's decision 2.)
8. What is the naming standard? (Recommended: `gmsa-<app>`, 15 characters or fewer, from the system's short name.)

It ends with five read-only checks to run in production first, the setup in order, a record of decisions and a glossary.

## Who may change an account

A stand-alone paper that asks a working group six questions about how changes to group managed service accounts (gMSAs) and delegated managed service accounts (dMSAs) are made once the agency automates them:

1. Does the automation make account changes itself? (Recommended: three narrow Active Directory rights, scoped by OU.)
2. Where do the automation's own account and other Tier 0 service accounts live? (Recommended: a separate Tier 0 OU that none of the automation's rights reach.)
3. How are hosts allowed to use a gMSA? (Recommended: one host group per gMSA.)
4. Who makes changes to a dMSA? (Recommended: a person in Domain Admins.)
5. Who deletes an account or removes it from a host? (Recommended: the automation disables; a person removes and deletes after a waiting period the group sets.)
6. What name does a new account get when the standard name is taken? (Recommended: change the system's short name on its record, never add a number.)

It assumes the reader hasn't read the workbook. It explains what a gMSA, a dMSA, the automation and Tier 0 are, gives each decision its options and a recommendation, and ends with a decision tree, the steps to put it in place, a record of decisions and a glossary. Its sources are Microsoft Learn and Akamai's BadSuccessor research.

## Fill it in at work

1. Download `forest-readiness-paper.docx` and `msa-decision-paper.docx`, from this folder, the pack zip, or the workbook's [Downloads](../../../docs/downloads.md) page.
2. Fill in the angle-bracket fields inside your agency: the agency, the working group and meeting date, each decision's record, the waiting period before a delete (no number is suggested), the Tier 0 OU and who administers it.
3. Nothing you write comes back to the public workbook.

## Files

| File | What it is |
|---|---|
| `forest-readiness-paper.docx` | The forest paper in Word, with two figures and a record table for each decision |
| `msa-decision-paper.docx` | The change paper in Word, with five figures and a record table for each decision |
| `*.html` | The sources: one page each that opens in a browser, figures drawn inline |
| `figures/` | The figures as PNGs, drawn from the pages by the build (`forest-figure-*`, `figure-*`) |
| `reference.docx` | Word styles only (headings, body, footer), used by the build |
| `build_decision_paper.py` | Rebuilds both `.docx` files from their `.html`, with the workbook's Word table style (`assets/landscape.lua`), and copies them to `docs/books/guides/files/` (`Forest_Readiness_Decision_Paper.docx`, `MSA_Change_Decision_Paper.docx`), the copies the site serves. Needs `cairosvg` and `pandoc` |

## How it relates to the workbook

The papers are the open-question version of decisions the workbook's own program has already taken: the managed service account standard in the [service accounts guide](../../../docs/books/guides/service-account-migration.md#msa-standard) and the production proposal in `../proposal/`. On purpose, they don't cite them, and they use their own example names (`gmsa-pipeline$`, `gmsa-assess$`). One difference: the program's retirement rule is 90 days disabled with no sign-in before a delete (WD-167), and the change paper leaves that number to the agency. The forest paper's recommendations match the standard's settings (WD-154, WD-159 to WD-161, WD-173, WD-187).
