# Verification — Learning path: The Platform Host, Built and Proved

Files: `docs/training/platform-host/index.md` and its modules, `01-one-host-built-from-a-list.md`, `02-building-the-lab-host.md`, `03-the-interface-check.md` and `04-evidence-backup-and-the-daily-run.md`.
Example code: `examples/platform-host`.
Verified: 2026-12-03

Method:
- The path adds no new product, directive or authorization facts. Every such fact a module states is carried by link from The Platform Host: An Implementation Guide (`docs/books/guides/platform-host-implementation.md`, facts read November 26 and 28, 2026, approved November 29, 2026), Book 10, Appendix B, Book 01, Chapter 03, Book 13, Chapter 03, Book 00, Chapter 08 and the decision register (WD-177, WD-178), and relies on those pages' verification logs and footnotes. New writing is limited to the path, the module framing, objectives, unit glue, knowledge-check questions and time estimates.
- The platform host has no developer workbook (the topic records "Not needed, because the build guide and the learning path's labs cover building and checking the host"), so the modules carry the labs themselves, as the Zero Trust Assessment and SD-WAN paths do, registered in `scripts/generate_labs.py` `KIT_PATHS`.
- **Lab 1 on fixtures (Modules 1, 3 and 4).** Every command was run on December 3, 2026, on Windows 11 in PowerShell 7.6.10, from a copy of `examples/platform-host`, in the order the modules give them, against `tests/fixtures/lab` (the two snapshots the `Platform host lab` workflow took of a real lab host on Windows Server 2025 on November 26, 2026). The output shown is what they printed. The same commands were run again in Windows PowerShell 5.1: the check's rows, the record lines and the evidence check's rows are the same; the evidence files' hashes differ between editions (`ConvertTo-Json` and the JSON writer differ), so the pages don't print them. `-AsOf` fixes the time each run is judged at, so the output doesn't depend on the day it's run. Module 1's `Invoke-Pester` step needs Pester 5, which PowerShell 7 has after Set Up for the Labs; Windows PowerShell 5.1's built-in Pester 3 doesn't accept `-Output`, so the page says PowerShell 7.
- **Lab 1 on a lab host (Module 2).** Not run by the authors on their own machine. The builder's output shown is the `Platform host lab` workflow's run of the same script on a fresh GitHub-hosted Windows Server 2025 runner on November 26, 2026, as the guide quotes it under Steps 1, 2, 5, 6 and the backup, in the order the builder prints it; the console's "Waiting for service" lines are left out. Steps 2 and 3 (the state folder, the service's account, `/api/healthz` and the anonymous `/api/v1/version` returning 403) are read from the builder's source and the Gitea snapshot's code (`Get-PhGiteaSnapshot.ps1` makes the same anonymous call). The fork option's `gh` commands follow the workflow's `workflow_dispatch` trigger and its artifact name, `platform-host-lab`.
- **Lab 2 (all modules).** Not run by the authors, as each page says. Module 2's Lab 2 uses only the guide's own read-only validation commands (`Test-ADServiceAccount`, `gitea admin auth list`, `azcmagent show`). Modules 3 and 4's Lab 2s repeat the workflow's own steps (the two collectors, the check, the Default Web Site drift step, `Test-PhEvidence` with the workflow's row format) and the guide's dump command with the lab builder's paths (`C:\FMPLab`). Module 4's list of what a dump holds is the guide's restore step's list, not a captured listing.
- Each knowledge-check answer links or names the section that teaches it; the answer was checked against that section's text.
- Time estimates are the program's planning figures *(design guidance)*, not measurements.
- Claim wording: the records *support* the controls; the assessor decides them. KSIs are written as indicators for cloud service providers that the agency lines its evidence up with. Every control-to-KSI pair in the modules' tables is one the guide's requirements table already uses.

## Noticed while verifying

- The kit now lists SC-7(5) among a record's controls (its `config/requirements.json`), so a check run with `-EvidencePath` prints `SC-7(5)` in its Controls line. The guide's Step 8, item 4 shows lab output from before that row was added, without it. The modules show what the kit prints today. The guide isn't changed here; its next lab refresh brings the output up to date.

## Claims

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | One governed host, one writer; a second writer would split the record; hot standby only after a recorded decision | Module 1, Unit 1 | carried | Book 01, Ch 03; Book 13, Ch 03; WD-178; guide, *hot standby* |
| 2 | Appendix B's six families; the list is closed | Module 1, Unit 2 | carried | Book 10, Appendix B; kit README |
| 3 | Eleven access-request items from five teams | Module 1, Unit 3 | carried | Guide, *Prerequisites* |
| 4 | Manifest pins; Microsoft publishes no hash for URL Rewrite and ARR; signer checked | Module 1, Unit 3, Labs 1 and 2 | carried; Lab 1 output as printed | Guide, *Release manifest*; `manifest/release-manifest.json` |
| 5 | Lab and production settings differ in account, certificate, Arc, backup path and database | Module 1, Lab 1, Step 3 | as printed | `config/settings.lab.json`, `config/settings.template.json` |
| 6 | 27 Pester tests pass | Module 1, Lab 1, Step 2; index | as printed | `tests/PlatformHost.Tests.ps1` |
| 7 | Seven milestones, owners and gates | Module 2 | carried | Book 00, Ch 08; guide, Steps 1 to 7 |
| 8 | Gitea on loopback; Default Web Site stopped; ARR host rewrite off; "Internal Server Error" on a refused unsigned push | Module 2, Units 1 and 2 | carried | Guide, Steps 1 and 2 |
| 9 | M-003, M-004, M-007 not built by the lab | Module 2, Unit 3 | carried | Guide, *What the lab proved* |
| 10 | The mirror is a quarantine copy | Module 2, Unit 3 | carried | Guide, Step 5; Appendix B, F.1 |
| 11 | PH-01 to PH-12 and their Appendix B sections | Module 3, Unit 1 | carried | Guide, Step 8 table |
| 12 | Windows snapshot needs local Administrators; Gitea snapshot GETs only with a read token | Module 3, Unit 2 | carried | Guide, Step 8, items 2 and 3; kit README |
| 13 | Check rows for the fixtures, the port 80 copy and two days later | Module 3, Lab 1 | as printed | `Test-PhInterfaces.ps1` on `tests/fixtures/lab` |
| 14 | Evidence record contents, chain and `Test-PhEvidence` rows | Module 4, Unit 1, Lab 1 | as printed | `Write-PhEvidence`, `Test-PhEvidence` |
| 15 | 24-hour recovery point, 4-hour recovery time; Gitea stopped for the dump; restore by hand; test it yearly and after upgrades | Module 4, Unit 2 | carried | WD-178; guide, *backup and restore* |
| 16 | Daily task under the gMSA; Read on IIS's configuration; wrapper script not in the kit | Module 4, Unit 3 | carried | Guide, Step 8, item 6 |
| 17 | RACI: infrastructure lead runs the check, the ISSO is accountable for its evidence | Module 4, Unit 3 | carried | Guide, *RACI* |
