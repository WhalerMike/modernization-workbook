---
title: "Module 4: Evidence, backup and the daily run"
description: "The guide's Step 8, items 6 and 7, its nightly backup and cold restore, its federal requirements and KSIs, and its RACI: each check run recorded as hashed, chained evidence with its SP 800-53 controls and KSIs; verifying an evidence folder and seeing a changed file caught; the nightly gitea dump, what a restore puts back and why it must be timed; and the daily scheduled run under the Gitea gMSA. Lab 1 records two check runs as evidence on your laptop and breaks one on purpose; Lab 2 records the lab host's run, takes a dump and opens it. About 45 minutes, with a knowledge check."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 00"
series-order: 4
review-status: approved
reviewed-sha256: ef0f81824a1d5ddd5237d9a6618ea4fff7c7f50ba8fde07c0f73fdd9d4b5829d
last-reviewed: 2027-01-01
---
# Module 4: Evidence, backup and the daily run {.unnumbered}

*Part of the [Platform Host learning path](index.md). The guide's [Step 8](../../books/guides/platform-host-implementation.md#step-8), items 6 and 7, [the nightly backup and the cold restore](../../books/guides/platform-host-implementation.md#backup-and-restore), [Federal requirements and KSIs](../../books/guides/platform-host-implementation.md#requirements) and the [RACI](../../books/guides/platform-host-implementation.md#raci). About 45 minutes.*

![The module in one picture.](../../images/diagrams/training/art/tr-ph-04-opening.png){#fig-tr-ph-04-opening fig-alt="Have You Ever Put the Backup Back? Module 4. If not, you do not know that it works. Step 1, Save it each night: And send it away. Step 2, Put it on the spare server: By hand, step by step. Step 3, Use a clock: Our goal is 4 hours. Step 4, Write it down: Do it again each year. Each day's check is sealed to the one before: If someone changes an old one, it shows. The server is the platform host. The yearly test is the least; test again after each Gitea upgrade."}

## Introduction (3 minutes)

A check that passed today says nothing about last month unless someone kept the result in a form nobody could quietly change. The kit records each run in a numbered folder with a record of its checks, their controls and KSIs, every file's SHA-256 and the hash of the record before it, so a changed or missing run breaks the chain. In this module you build that record, break it on purpose, take the backup the recovery point depends on, and see how the check runs every day.

**The federal requirement.** The full table is the guide's [Federal requirements and KSIs, by step](../../books/guides/platform-host-implementation.md#requirements).

| Requirement | KSI | Evidence |
|---|---|---|
| AU-9: records protected from modification | KSI-MLA-OSM | `SHA256SUMS` and the chain of records; `Test-PhEvidence` |
| CA-7: continuous monitoring | KSI-MLA-EVC | One record per daily run |
| CP-9 and CP-10: backup and recovery | KSI-RPL-ABO | The newest dump inside the recovery point (PH-11); the restore test's timed record |

The records support these controls; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP 20x indicators for cloud service providers: the agency lines its own evidence up with what its providers report against them and doesn't report KSIs itself.

## Learning objectives (1 minute)

After this module, you'll be able to:

- record a check run as evidence with a change record, and say what each record holds;
- verify an evidence folder and recognize a changed file;
- take the nightly dump and say what a restore puts back and why it must be timed;
- describe the daily scheduled run, its account and what still has to be built;
- read the RACI: who runs the check and who is accountable for its evidence.

## Prerequisites (1 minute)

- [Module 3](03-the-interface-check.md), and its Lab 1's two run folders on your laptop. For Lab 2, the lab host and its `host-run` folder.

## Unit 1: Hashed, chained records (8 minutes)

Read the guide's Step 8, item 7. With `-EvidencePath`, the check copies the run's snapshots and results into `runs/<n>-check`, writes `records/<n>-check.json` and refreshes `SHA256SUMS`. Each record lists the checks with their SP 800-53 Rev 5 controls and KSIs (from the kit's `config/requirements.json`), every file's SHA-256, and the SHA-256 of the record before it. `Test-PhEvidence` checks that every file is listed and unchanged and that the chain is unbroken. A record with findings is still evidence: it shows the check ran and what it found.

## Unit 2: The nightly backup and the cold restore (8 minutes)

Read the guide's [nightly backup and cold restore](../../books/guides/platform-host-implementation.md#backup-and-restore). [WD-178](../../about/decision-register.md#wd-178) sets a cold standby by default: a 24-hour recovery point and a 4-hour recovery time. A scheduled task under the gMSA stops Gitea, runs `gitea dump`, starts Gitea and ships the archive. Gitea has no restore command; its documentation gives the steps by hand. A restore that hasn't been tried isn't a recovery time: restore to the standby at least once a year and after each Gitea upgrade, time it against the 4 hours, and keep the record with the check's evidence. The lab took a dump but didn't restore it, so the guide lists the restore time under [What couldn't be verified](../../books/guides/platform-host-implementation.md#what-couldnt-be-verified).

## Unit 3: The daily run and who owns it (6 minutes)

Read the guide's Step 8, item 6, and the [RACI](../../books/guides/platform-host-implementation.md#raci). The check runs daily as a scheduled task under the Gitea gMSA, which needs Read on IIS's configuration folder, granted by the change record, not administrator rights. The wrapper script that runs the three commands and raises a ticket on exit code 1 isn't in the kit yet, and the gMSA as a task principal is common practice that Learn doesn't document; both are marked in the guide. The infrastructure lead runs the check; the ISSO is accountable for its evidence.

## Exercise: Lab 1, on your laptop {#ph-lab-1-m4}
*About 10 minutes. No server, no tenant.*

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Record the clean run
$Run = 'C:\FMWLabs\results\platform-host\run-1'
$Run2 = 'C:\FMWLabs\results\platform-host\run-2'
$Ev = 'C:\FMWLabs\results\platform-host\evidence'
.\Test-PhInterfaces.ps1 -SettingsPath .\config\settings.lab.json -RunPath $Run -AsOf 2026-11-26T06:00:00Z -EvidencePath $Ev -ChangeRecord CHG0001234 | Select-Object -Last 3

# Step 2: Record the run with the port 80 finding
.\Test-PhInterfaces.ps1 -SettingsPath .\config\settings.lab.json -RunPath $Run2 -AsOf 2026-11-26T06:05:00Z -EvidencePath $Ev -ChangeRecord CHG0001234 | Select-Object -Last 3
"exit $LASTEXITCODE"

# Step 3: Look inside the folder and the second record
Get-ChildItem -Path $Ev -Recurse -File | ForEach-Object { $_.FullName.Substring($Ev.Length + 1) }
Get-Content -Raw "$Ev\records\0002-check.json" | ConvertFrom-Json | Format-List sequence, result, findings, environment, changeRecord, claim

# Step 4: Verify the folder
Import-Module .\powershell\PlatformHost\PlatformHost.psm1 -Force
Test-PhEvidence -EvidencePath $Ev | ForEach-Object { '{0,-6} {1,-8} {2}' -f $_.Check, $_.Status, $_.Detail }

# Step 5: Change one byte of the first run, and verify again
Add-Content -Path "$Ev\runs\0001-check\results.json" -Value ' '
Test-PhEvidence -EvidencePath $Ev | ForEach-Object { '{0,-6} {1,-8} {2}' -f $_.Check, $_.Status, $_.Detail }

# Step 6: Back it out
Remove-Item -Recurse -Force C:\FMWLabs\results\platform-host
```

:::

<!-- labs:end -->

You record Module 3's two runs as evidence, verify the folder, then change one file and watch the check catch it.

- **You need:** PowerShell 7 (or Windows PowerShell 5.1: the rows are the same, the hashes differ), the kit from [Get the code](index.md#get-the-code), and Module 3, Lab 1's `run-1` and `run-2` folders.
- **You'll replace:** nothing.

1. **Record the clean run.** From `C:\FMWLabs\platform-host-code\platform-host`, with a fictional change record:

    ```powershell
    $Run = 'C:\FMWLabs\results\platform-host\run-1'
    $Run2 = 'C:\FMWLabs\results\platform-host\run-2'
    $Ev = 'C:\FMWLabs\results\platform-host\evidence'
    .\Test-PhInterfaces.ps1 -SettingsPath .\config\settings.lab.json -RunPath $Run -AsOf 2026-11-26T06:00:00Z -EvidencePath $Ev -ChangeRecord CHG0001234 | Select-Object -Last 3
    ```

    ```text
    Record 1: Pass (0 findings)
    Controls: AC-3, AC-6, AU-12, AU-2, CA-7, CM-2, CM-6, CM-7, CM-8, CP-10, CP-9, IA-5, SC-12, SC-7, SC-7(5), SC-8, SI-4, SI-7
    KSIs:     KSI-CNA-MAT, KSI-CNA-RNT, KSI-IAM-ELP, KSI-IAM-SNU, KSI-MLA-EVC, KSI-MLA-LET, KSI-PIY-GIV, KSI-RPL-ABO, KSI-SVC-ACM, KSI-SVC-ASM, KSI-SVC-SIN, KSI-SVC-VRI
    ```

2. **Record the run with the port 80 finding,** five minutes later:

    ```powershell
    .\Test-PhInterfaces.ps1 -SettingsPath .\config\settings.lab.json -RunPath $Run2 -AsOf 2026-11-26T06:05:00Z -EvidencePath $Ev -ChangeRecord CHG0001234 | Select-Object -Last 3
    "exit $LASTEXITCODE"
    ```

    ```text
    Record 2: Findings (1 findings)
    Controls: AC-3, AC-6, AU-12, AU-2, CA-7, CM-2, CM-6, CM-7, CM-8, CP-10, CP-9, IA-5, SC-12, SC-7, SC-7(5), SC-8, SI-4, SI-7
    KSIs:     KSI-CNA-MAT, KSI-CNA-RNT, KSI-IAM-ELP, KSI-IAM-SNU, KSI-MLA-EVC, KSI-MLA-LET, KSI-PIY-GIV, KSI-RPL-ABO, KSI-SVC-ACM, KSI-SVC-ASM, KSI-SVC-SIN, KSI-SVC-VRI
    exit 1
    ```

3. **Look inside the folder and the second record:**

    ```powershell
    Get-ChildItem -Path $Ev -Recurse -File | ForEach-Object { $_.FullName.Substring($Ev.Length + 1) }
    Get-Content -Raw "$Ev\records\0002-check.json" | ConvertFrom-Json | Format-List sequence, result, findings, environment, changeRecord, claim
    ```

    ```text
    SHA256SUMS
    records\0001-check.json
    records\0002-check.json
    runs\0001-check\results.json
    runs\0001-check\snapshot-gitea.json
    runs\0001-check\snapshot-windows.json
    runs\0002-check\results.json
    runs\0002-check\snapshot-gitea.json
    runs\0002-check\snapshot-windows.json

    sequence     : 2
    result       : Findings
    findings     : 1
    environment  : lab
    changeRecord : CHG0001234
    claim        : Supports the controls listed; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP 20x indicators for cloud
                   service providers; this record lines the agency's evidence up with them.
    ```

    The record also holds every check with its controls and KSIs, every file's SHA-256, and `previousRecordSha256`, the hash of record 1.

4. **Verify the folder:**

    ```powershell
    Import-Module .\powershell\PlatformHost\PlatformHost.psm1 -Force
    Test-PhEvidence -EvidencePath $Ev | ForEach-Object { '{0,-6} {1,-8} {2}' -f $_.Check, $_.Status, $_.Detail }
    ```

    ```text
    SUMS   Pass     8 files match SHA256SUMS
    CHAIN  Pass     2 records, chain unbroken
    ```

5. **Change one byte of the first run, and verify again:**

    ```powershell
    Add-Content -Path "$Ev\runs\0001-check\results.json" -Value ' '
    Test-PhEvidence -EvidencePath $Ev | ForEach-Object { '{0,-6} {1,-8} {2}' -f $_.Check, $_.Status, $_.Detail }
    ```

    ```text
    SUMS   Finding  runs/0001-check/results.json changed
    CHAIN  Finding  runs/0001-check/results.json doesn't match 0001-check.json
    ```

    Both the list and the record catch it. In production the evidence folder is write-protected from everyone but the task's account; this is what an ISSO's own check finds if anything changes anyway.

6. **Back it out.** The lab folders are yours to delete:

    ```powershell
    Remove-Item -Recurse -Force C:\FMWLabs\results\platform-host
    ```

## Exercise: Lab 2, the lab host {#ph-lab-2-m4}
*About 15 minutes. Not run by the authors. The disposable lab host from Module 2, never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Record the host's run
./Test-PhInterfaces.ps1 -SettingsPath ./config/settings.lab.json -RunPath C:\FMWLabs\results\platform-host\host-run -EvidencePath C:\FMWLabs\results\platform-host\host-evidence | Select-Object -Last 3

# Step 2: Take a dump, as the nightly job does
Stop-Service gitea
& C:\FMPLab\Gitea\gitea.exe --config C:\FMPLab\Gitea\custom\conf\app.ini --work-path C:\FMPLab\Gitea dump --file "C:\FMPLab\Backups\gitea-dump-$((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')).zip" --type zip
Start-Service gitea
Get-ChildItem C:\FMPLab\Backups -Filter 'gitea-dump-*.zip' | Sort-Object LastWriteTime | Select-Object -Last 1 Name, Length

# Step 3: Open the dump in a scratch folder
$dump = Get-ChildItem C:\FMPLab\Backups -Filter 'gitea-dump-*.zip' | Sort-Object LastWriteTime | Select-Object -Last 1
Expand-Archive -Path $dump.FullName -DestinationPath C:\FMWLabs\results\platform-host\restore-look -Force
Get-ChildItem C:\FMWLabs\results\platform-host\restore-look | Select-Object Name

# Step 4: Verify the host's evidence folder
Import-Module .\powershell\PlatformHost\PlatformHost.psm1 -Force
Test-PhEvidence -EvidencePath C:\FMWLabs\results\platform-host\host-evidence | ForEach-Object { '{0,-6} {1,-8} {2}' -f $_.Check, $_.Status, $_.Detail }

# Step 5: Back it out
Remove-Item -Recurse -Force C:\FMWLabs\results\platform-host\restore-look
```

:::

<!-- labs:end -->

You record the lab host's check run as evidence, take a fresh dump the way the nightly job does, and open it to see what a restore would put back.

- **You need:** the lab host from Module 2 and the `host-run` folder from Module 3, Lab 2, as administrator.
- **You'll replace:** nothing.

1. **Record the host's run.** In PowerShell 7.6, from `C:\FMWLabs\platform-host-code\platform-host`:

    ```powershell
    ./Test-PhInterfaces.ps1 -SettingsPath ./config/settings.lab.json -RunPath C:\FMWLabs\results\platform-host\host-run -EvidencePath C:\FMWLabs\results\platform-host\host-evidence | Select-Object -Last 3
    ```

    It prints `Record 1: Pass (0 findings)` and the controls and KSIs, as in Lab 1, Step 1.

2. **Take a dump, as the nightly job does.** In Windows PowerShell 5.1, as administrator. Gitea stops for the dump, as its documentation says:

    ```powershell
    Stop-Service gitea
    & C:\FMPLab\Gitea\gitea.exe --config C:\FMPLab\Gitea\custom\conf\app.ini --work-path C:\FMPLab\Gitea dump --file "C:\FMPLab\Backups\gitea-dump-$((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')).zip" --type zip
    Start-Service gitea
    Get-ChildItem C:\FMPLab\Backups -Filter 'gitea-dump-*.zip' | Sort-Object LastWriteTime | Select-Object -Last 1 Name, Length
    ```

    The last line names the new dump. The next check run's PH-11 reports it, a few minutes old.

3. **Open the dump in a scratch folder** to see what a restore puts back:

    ```powershell
    $dump = Get-ChildItem C:\FMPLab\Backups -Filter 'gitea-dump-*.zip' | Sort-Object LastWriteTime | Select-Object -Last 1
    Expand-Archive -Path $dump.FullName -DestinationPath C:\FMWLabs\results\platform-host\restore-look -Force
    Get-ChildItem C:\FMWLabs\results\platform-host\restore-look | Select-Object Name
    ```

    Compare the list with the guide's [restore steps](../../books/guides/platform-host-implementation.md#backup-and-restore): `app.ini`, the data and log folders, the repositories, and the database dump, `gitea-db.sql`. A real restore test puts each back on a standby built from Steps 1 and 2 and is timed against WD-178's 4 hours.

4. **Verify the host's evidence folder:**

    ```powershell
    Import-Module .\powershell\PlatformHost\PlatformHost.psm1 -Force
    Test-PhEvidence -EvidencePath C:\FMWLabs\results\platform-host\host-evidence | ForEach-Object { '{0,-6} {1,-8} {2}' -f $_.Check, $_.Status, $_.Detail }
    ```

    `SUMS` and `CHAIN` both read `Pass`.

5. **Back it out.** Delete the scratch folder. When you've finished the path, throw the lab machine away, as the builder's last line says:

    ```powershell
    Remove-Item -Recurse -Force C:\FMWLabs\results\platform-host\restore-look
    ```

## Knowledge check (5 minutes)

1. What does each evidence record hold besides the check rows?
    a. Nothing else.
    b. The controls and KSIs, every file's SHA-256, the change record, and the hash of the record before it.
    c. The administrator's password.

2. You add one space to an old run's `results.json`. What does `Test-PhEvidence` report?
    a. Nothing: whitespace doesn't count.
    b. `SUMS` and `CHAIN` both report a finding naming the file.
    c. Only the newest record is checked.

3. Why must the restore be tested and timed?
    a. Gitea requires it.
    b. A restore that hasn't been tried isn't a recovery time; WD-178's 4 hours is a target until the agency's own test, so the timed record is the evidence for CP-10.
    c. The dump is encrypted.

4. Who is accountable for the daily check's evidence?
    a. The infrastructure lead, who runs it.
    b. The ISSO, as the guide's RACI shows; the infrastructure lead runs the check.
    c. The program steward.

5. A record shows `result: Findings`. Is it still evidence?
    a. No, only passing runs are kept.
    b. Yes: it shows the check ran and what it found, and it is chained like any other record.
    c. Only if the finding is fixed the same day.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** See Unit 1 and Lab 1, Step 3.
2. **b.** See Lab 1, Step 5.
3. **b.** See Unit 2 and the guide's [backup and restore](../../books/guides/platform-host-implementation.md#backup-and-restore).
4. **b.** See Unit 3 and the guide's [RACI](../../books/guides/platform-host-implementation.md#raci).
5. **b.** See Unit 1.
:::

## Summary (2 minutes)

You recorded check runs as hashed, chained evidence, caught a changed file, took the nightly dump and opened it, and saw who owns the daily run. **Evidence an ISSO keeps from this path:** the evidence folder with its `SHA256SUMS` and chained records, one per daily run; the restore test's timed record; the approved access request and release manifest from Module 1; and each milestone's gate record from Module 2.

::: {.callout-tip}
## Continue the path
[← Previous: Module 3](03-the-interface-check.md) · [Learning path](index.md)
:::
