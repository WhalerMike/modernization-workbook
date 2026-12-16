# Security tool selection, as code

An agency often has to choose between a security tool it already owns and a specialist product. This kit checks the records behind that choice, so every number in the decision leads back to a file. It is the code behind the [security tool selection guide](../../docs/books/guides/security-tool-selection-implementation.md) and the developer workbook [*Building Security Tool Selection*](../../docs/project-plans/developer-workbooks/security-tool-selection/index.md).

- **Read only.** It makes two reads, both listed in `config/calls.json`: the tenant's licenses through Microsoft Graph, and the public FedRAMP Marketplace data. It writes nothing to the tenant.
- **No winner, no score.** It compares and adds up. The CISO decides, and the authorizing official decides each remaining gap.
- **Evidence.** Every run writes a folder with a manifest. `Invoke-TsEvidence.ps1` records it with its controls, KSIs and file hashes, chained to the record before it.

Illustrative: tested on fictional files, not in a live tenant. Every product, price and result in the fixtures is made up. Microsoft 365 GCC (Moderate), with `commercial` for a commercial test tenant.

## Layout

```
Export-TsSnapshot.ps1        Ch 01  licenses and FedRAMP listings, dated (-FixturePath reads files)
Invoke-TsInventory.ps1       Ch 01  the tool register against the licenses
Invoke-TsRequirement.ps1     Ch 02  the requirement record and the pilot plan
Invoke-TsAuthorization.ps1   Ch 03  the shortlist against the FedRAMP listings
Invoke-TsCoverage.ps1        Ch 04  each tool's devices against the inventory
Invoke-TsPilot.ps1           Ch 05  antivirus mode, test results, hours and cost
Invoke-TsDecision.ps1        Ch 06  missed musts, the numbers, the gap and decision records
Invoke-TsChange.ps1          Ch 07  unwatched days, detections moved, logs kept
Invoke-TsRetirement.ps1      Ch 07  what is left of the old tool
Invoke-TsReassess.ps1        Ch 08  what changed since the last approved snapshot
Invoke-TsCaseRun.ps1         Ch 08  every check the case is ready for, recorded as evidence
Invoke-TsEvidence.ps1        Ch 08  record a run; -Check verifies the chain and a stage's go/no-go
config/                      the two reads, ten functions with their service plans, requirements
templates/                   the inputs the agency fills
powershell/ToolSelection/    the module (parts/*.ps1, one file per subject)
deploy/                      Ch 09  settings template, preflight, scheduled run
tests/                       Pester 5; make_fixtures.py writes the fictional case
```

## Try it

```powershell
./Invoke-TsCaseRun.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-06-22 -EvidencePath out/evidence -AsOf 2026-10-30T12:00:00Z
./Invoke-TsEvidence.ps1 -EvidencePath out/evidence -Check
```

Some checks fail on purpose: each chapter's lab finds a planted problem.

## In a test tenant

You need the Microsoft.Graph.Authentication and Microsoft.Graph.Identity.DirectoryManagement modules, and the permission `LicenseAssignment.Read.All`.

```powershell
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes LicenseAssignment.Read.All -NoWelcome
./Export-TsSnapshot.ps1 -SettingsPath <settings-file> -OutputPath out/snapshot
./Invoke-TsInventory.ps1 -SettingsPath <settings-file> -SnapshotPath out/snapshot -OutputPath out/inventory
```

`<settings-file>` is your copy of `deploy/settings.template.json`. Never use production for a first run.

## Federal requirements and evidence

| Step | NIST SP 800-53 Rev 5 | KSIs | What the ISSO keeps |
|---|---|---|---|
| Snapshot, register (G1) | CM-8 | KSI-PIY-GIV | the snapshot, `functions.csv`, `owned-plans.csv` |
| Requirement, pilot plan (G2, G4) | SA-4, CA-2, CM-3(2) | KSI-PIY-RIS | both signed records |
| Shortlist (G3) | SA-9, SR-3 | KSI-SCR-MIT, KSI-SCR-MON | `fedramp-status.csv` |
| Coverage (G5, G7) | SI-4, CA-2 | KSI-MLA-RVL, KSI-PIY-RIS | `coverage.csv`, `devices.csv` |
| Pilot results (G5) | SI-4, AU-6, CA-2 | KSI-MLA-RVL, KSI-PIY-RIS | `detections.csv`, `effort.csv`, `cost.csv`, the raw evidence |
| Decision (G6) | RA-3, CA-5, CA-6 | KSI-SCR-MIT | `matrix.csv`, the gap and decision records |
| Change (G7) | CM-3, SI-4, AU-11 | KSI-CMT-LMC, KSI-MLA-RVL, KSI-MLA-OSM | `monitoring-gaps.csv`, the rule and log lists |
| Retirement (G8) | CM-8, AC-2, MP-6 | KSI-PIY-GIV, KSI-IAM-APM | the software lists, the retirement list |
| Reassessment (G8) | CA-7, SA-9 | KSI-MLA-EVC, KSI-SCR-MON | `changes.csv`, the trigger log |

The pairs are in `config/requirements.json`. The evidence supports these controls; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP's indicators for cloud service providers. The agency lines its own evidence up with them and doesn't report them itself.

## Your inputs stay at work

The kit ships neutral templates and fictional examples. Keep the filled registers, quotes, test results, device lists and evidence inside the agency's boundary. They name contracts, prices, and the places where monitoring is weak. Vendor quotes may also be procurement sensitive, so ask the contracting officer who may see them.

[`copilot-prompts.md`](copilot-prompts.md) has prompts for drafting the inputs in Microsoft 365 Copilot Chat at work.

## Run the tests

```powershell
Invoke-Pester -Path tests
Invoke-Pester -Path deploy/tests
```

You need PowerShell 7.1 or later and Pester 5. No module, tenant or network is needed. Each test has its chapter's tag (`ch01` to `ch09`).
