# Microsoft Sentinel, checked against the agency's own plan

A Sentinel workspace drifts: sources go quiet, retention keeps its default, and rules get edited in the portal. This kit reads one workspace and compares it with three things the agency writes down: the source register, the rule library and the change log. It is the code behind the [Microsoft Sentinel guide](../../docs/books/guides/sentinel-implementation.md) and the developer workbook [*Building Microsoft Sentinel*](../../docs/project-plans/developer-workbooks/microsoft-sentinel/index.md).

- **Read only.** Every read is in `config/calls.json`: eight Azure Resource Manager GETs and six Log Analytics queries. One role, Microsoft Sentinel Reader on the workspace, covers them all. The kit writes nothing to Azure.
- **No data isn't good news.** A read that fails is recorded as unavailable and warned about, never shown as "no problems".
- **Evidence.** Every run writes a folder with a manifest. `Invoke-SnEvidence.ps1` records it with its controls, KSIs and file hashes, chained to the record before it.

Illustrative: tested on fictional files, not in a live tenant. No KQL query or Bicep file was run. The workspace, people and volumes in the fixtures are made up. Microsoft 365 GCC (Moderate) with commercial Azure, or `commercial` for a commercial test tenant.

## Layout

```
Export-SnSnapshot.ps1     Ch 01  the workspace, dated (-FixturePath reads files)
Invoke-SnInventory.ps1    Ch 01  tables, rules and access nobody has explained
Invoke-SnRegister.ps1     Ch 02  the source register
Invoke-SnDelivery.ps1     Ch 03  quiet tables, drops in volume, the silence test
Invoke-SnRetention.ps1    Ch 04  plans, days and the evidence copy
Invoke-SnRules.ps1        Ch 05  the workspace's rules against the library
Invoke-SnCost.ps1         Ch 06  volume, budget and reductions
Invoke-SnMove.ps1         Ch 07  the move to the Defender portal
Invoke-SnOperate.ps1      Ch 08  changes since the approved snapshot, rule health
Invoke-SnCaseRun.ps1      Ch 08  every check, recorded as evidence
Invoke-SnEvidence.ps1     Ch 08  record a run; -Check verifies the chain and a stage's go/no-go
config/                   the reads, the roles, the ten logging activities, requirements
queries/                  the six KQL queries
rules/                    a sample rule library, one JSON file per rule
templates/                the inputs the agency fills
powershell/SentinelOps/   the module (parts/*.ps1, one file per subject)
deploy/                   Ch 09  settings template, preflight, scheduled run; rules.bicep (Ch 05)
tests/                    Pester 5; make_fixtures.py writes the fictional workspace
```

## Try it

```powershell
./Invoke-SnCaseRun.ps1 -SettingsPath tests/fixtures/settings.october.json -SnapshotPath tests/fixtures/snapshots/2026-10-05 -AsOf 2026-10-05T12:00:00Z
```

Most checks fail on purpose: this is the first look at a workspace nobody has tended. Each chapter's lab finds one part of it, then runs the same check on the November snapshot, after the fixes.

## In a test tenant

You need the Az.Accounts and Az.OperationalInsights modules, and the Microsoft Sentinel Reader role on the workspace.

```powershell
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id> -Subscription <subscription-id>
./Export-SnSnapshot.ps1 -SettingsPath <settings-file> -OutputPath out/snapshot
./Invoke-SnInventory.ps1 -SettingsPath <settings-file> -SnapshotPath out/snapshot -OutputPath out/inventory
```

`<settings-file>` is your copy of `deploy/settings.template.json`. Never use production for a first run.

## Federal requirements and evidence

| Step | NIST SP 800-53 Rev 5 | KSIs | What the ISSO keeps |
|---|---|---|---|
| Snapshot, inventory (G1) | CM-8, AC-6 | KSI-PIY-GIV, KSI-IAM-ELP | the snapshot, `tables.csv`, `rules.csv`, `access.csv` |
| Register (G2) | AU-2, AU-11 | KSI-MLA-LET, KSI-MLA-OSM | `register.csv`, `activities.csv` |
| Delivery (G3) | AU-12, AU-5, AU-6(3) | KSI-MLA-LET, KSI-MLA-OSM | `freshness.csv`, `volume.csv`, `silence-tests.csv` |
| Retention (G4) | AU-11, AU-9 | KSI-MLA-OSM | `retention.csv` |
| Rules (G5) | CM-3(2), CM-2, SI-4 | KSI-CMT-VTD, KSI-MLA-EVC, KSI-MLA-RVL | `rules.csv`, `extra-rules.csv` |
| Cost (G6) | AU-4 | none | `volume.csv`, `cuts.csv` |
| Portal move (G7) | IR-4, CM-3, AU-6 | KSI-INR-RIR, KSI-CMT-LMC, KSI-MLA-RVL | `move.json`, `automation.csv`, `runbook-links.csv` |
| Monthly run (G8) | AU-6, CA-7, AU-5 | KSI-MLA-RVL, KSI-MLA-EVC, KSI-MLA-OSM | `drift.csv` |

The pairs are in `config/requirements.json`. The evidence supports these controls; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP's indicators for cloud service providers. The agency lines its own evidence up with them and doesn't report them itself.

## Your inputs stay at work

The kit ships neutral templates and fictional examples. Keep the filled register, rule library, access list, snapshots and evidence inside the agency's boundary. Together they show an attacker what isn't watched.

[`copilot-prompts.md`](copilot-prompts.md) has prompts for drafting the inputs in Microsoft 365 Copilot Chat at work.

## Run the tests

```powershell
Invoke-Pester -Path tests
Invoke-Pester -Path deploy/tests
```

You need PowerShell 7.1 or later and Pester 5. No module, tenant or network is needed. Each test has its chapter's tag (`ch01` to `ch09`).
