---
title: "Module 1: One host, built from a list"
description: "Why the program keeps its source of truth on one governed server with one writer, the closed list of its interfaces in Book 10, Appendix B, and the guide's two lists that come before any build: the access request and the release manifest. Lab 1 reads the manifest and the two settings files and runs the kit's tests on your laptop; Lab 2 checks real downloads against the manifest on a disposable Windows Server 2025 machine. About 40 minutes, with a knowledge check."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 00"
series-order: 1
review-status: approved
reviewed-sha256: 58e87a4af2305b968c7cbbf1c33b0bf870ef6722579a6e0b3533db6bd45df0fa
last-reviewed: 2027-01-01
---
# Module 1: One host, built from a list {.unnumbered}

*Part of the [Platform Host learning path](index.md). The guide's [How to read](../../books/guides/platform-host-implementation.md#how-to-read), [the host at a glance](../../books/guides/platform-host-implementation.md#at-a-glance), [prerequisites](../../books/guides/platform-host-implementation.md#prerequisites) and [release manifest](../../books/guides/platform-host-implementation.md#release-manifest). About 40 minutes.*

![The module in one picture.](../../images/diagrams/training/art/tr-ph-01-opening.png){#fig-tr-ph-01-opening fig-alt="Write the List First: Module 1. Then build the server to match. How it often goes: Build it. Forget it. One person knows how; An assessor finds the open doors. How we do it: List it. Then build it. Every door is written down; Every program is checked first. You need eleven things from five teams: Ask for them all at once, before you start."}

## Introduction (3 minutes)

A repository server is usually built once by hand and then left, its configuration known only to whoever built it, and its interfaces found by an assessor rather than listed by its owner. The platform host is built the other way round: the list comes first. Appendix B lists every interface the host may have, the access request lists everything the build needs from other teams, and the release manifest lists every binary the build downloads, with its hash. In this module you read those lists and see how the kit turns them into something a script can check.

**The federal requirement.** The full table is the guide's [Federal requirements and KSIs, by step](../../books/guides/platform-host-implementation.md#requirements).

| Requirement | KSI | Evidence |
|---|---|---|
| CM-2 and SI-7: a known baseline; the running binary is the pinned one | KSI-SVC-ACM, KSI-SVC-VRI | The release manifest, reviewed as a change; PH-09 in every check run |
| CM-7: only the functions and ports the list names | — | Appendix B's closed list; PH-01 and PH-02 |
| CM-8: the host in the inventory | KSI-PIY-GIV | The access request; Azure Arc once M-007 is done (PH-12) |

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain why the program has one governed host and one writer, and what the host is not;
- say where each part of the host is described, so you read it there rather than in the guide;
- read the access request and say which team supplies each item;
- read the release manifest and check a download against its SHA-256 and, for Microsoft's installers, its signer;
- name the differences between the lab's settings and production's.

## Prerequisites (1 minute)

- The path's [Get the code](index.md#get-the-code).

## Unit 1: One host, one writer (8 minutes)

Read [Book 01, Chapter 03](../../books/b01-transformation-arc/03-platform-foundation.md): why the program has one governed server, the roles it plays, and what it is not. Then read [Book 13, Chapter 03's *Where the record lives*](../../books/b13-governance/03-one-authoritative-record.md#where-the-record-lives): the host holds the authoritative record, so a second writer would split it. That is why [WD-178](../../about/decision-register.md#wd-178)'s standby is cold by default, and why a hot standby is a decision to record before it's built ([the guide's note](../../books/guides/platform-host-implementation.md#hot-standby)).

## Unit 2: A closed list of interfaces (8 minutes)

Skim [Book 10, Appendix B](../../books/b10-cloud-boundary/appendix-b-platform-host-interfaces.md). It lists every conversation the finished host has, in six families (A to F): client and operator transport, identity, the cloud management plane, governance, administration, and supply chain and data. Each has its boundary, authentication, controls and egress. The list is closed: anything not on it is a finding. The guide links to Appendix B's sections rather than copying them, and the kit's interface check (Module 3) compares the host with it.

Then read the guide's [How to read this guide](../../books/guides/platform-host-implementation.md#how-to-read) for which shell runs what: Windows PowerShell 5.1 for the Windows feature, IIS, firewall, service and Active Directory steps; PowerShell 7.6 for Gitea's REST API, Microsoft Graph and Azure.

## Unit 3: The access request and the release manifest (10 minutes)

Read the guide's [prerequisites](../../books/guides/platform-host-implementation.md#prerequisites). The build needs eleven items from five teams, from the server and the gMSA to the Arc onboarding service principal and the backup storage account. They go in as one request, with the change record, before M-001.

Then read [the release manifest](../../books/guides/platform-host-implementation.md#release-manifest). Every binary is pinned to a URL and a SHA-256. Gitea and Git for Windows publish their hashes; Microsoft publishes none for URL Rewrite and ARR, so the manifest records the hash of a download whose Microsoft Authenticode signature was valid, and checks the signer too. The manifest is the upgrade's change record: a new version means a new manifest, reviewed like any other change.

## Exercise: Lab 1, on your laptop {#ph-lab-1-m1}
*About 10 minutes. No server, no tenant.*

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Read the manifest
$m = Get-Content -Raw .\manifest\release-manifest.json | ConvertFrom-Json
$m.components | Format-Table id, version, @{ n = 'SHA-256'; e = { if ($_.sha256) { $_.sha256.Substring(0, 12) + '...' } else { '(none)' } } }, signer -AutoSize

# Step 2: Run the kit's tests
Invoke-Pester -Path .\tests -Output None -PassThru | Select-Object Result, PassedCount, FailedCount

# Step 3: Compare the lab's expectations with production's
$lab = Get-Content -Raw .\config\settings.lab.json | ConvertFrom-Json
$prod = Get-Content -Raw .\config\settings.template.json | ConvertFrom-Json
'serviceAccount', 'allowSelfSigned', 'requireArc', 'backupPath' | ForEach-Object { [pscustomobject]@{ Setting = $_; Lab = $lab.expected.$_; Production = $prod.expected.$_ } } | Format-Table -AutoSize
($prod.expected.appIni | Where-Object section -EQ 'database') | Format-Table section, key, value -AutoSize
```

:::

<!-- labs:end -->

You read the manifest and the two settings files the way the kit does, and run the kit's tests.

- **You need:** PowerShell 7 with Pester 5, and the kit from [Get the code](index.md#get-the-code).
- **You'll replace:** nothing.

1. **Read the manifest.** In PowerShell 7, from `C:\FMWLabs\platform-host-code\platform-host`:

    ```powershell
    $m = Get-Content -Raw .\manifest\release-manifest.json | ConvertFrom-Json
    $m.components | Format-Table id, version, @{ n = 'SHA-256'; e = { if ($_.sha256) { $_.sha256.Substring(0, 12) + '...' } else { '(none)' } } }, signer -AutoSize
    ```

    ```text
    id         version SHA-256         signer
    --         ------- -------         ------
    gitea      28.4.0  f67cfc9179db...
    git        2.56.1  c330c72e10b4...
    urlrewrite 2.1     37342ff2f585... Microsoft Corporation
    arr        3.0     fb61fdb71017... Microsoft Corporation
    ```

    Only the two Microsoft installers carry a signer: their hashes were recorded from a download whose signature was valid, so the build checks both.

2. **Run the kit's tests.** They use the lab workflow's own snapshots, so they need no server:

    ```powershell
    Invoke-Pester -Path .\tests -Output None -PassThru | Select-Object Result, PassedCount, FailedCount
    ```

    ```text
    Result      : Passed
    PassedCount : 27
    FailedCount : 0
    ```

3. **Compare the lab's expectations with production's.** The check reads one settings file; the lab and production differ where the lab has no domain or tenant:

    ```powershell
    $lab = Get-Content -Raw .\config\settings.lab.json | ConvertFrom-Json
    $prod = Get-Content -Raw .\config\settings.template.json | ConvertFrom-Json
    'serviceAccount', 'allowSelfSigned', 'requireArc', 'backupPath' | ForEach-Object { [pscustomobject]@{ Setting = $_; Lab = $lab.expected.$_; Production = $prod.expected.$_ } } | Format-Table -AutoSize
    ($prod.expected.appIni | Where-Object section -EQ 'database') | Format-Table section, key, value -AutoSize
    ```

    ```text
    Setting         Lab               Production
    -------         ---               ----------
    serviceAccount  LocalSystem       CORP\gmsa-fmpgitea$
    allowSelfSigned True              False
    requireArc      False             True
    backupPath      C:\FMPLab\Backups E:\Backups\Staging

    section  key     value
    -------  ---     -----
    database DB_TYPE postgres
    ```

    The lab runs Gitea as Local System with a self-signed certificate, SQLite and no Arc agent; production expects the gMSA, the enterprise certificate, PostgreSQL and Arc. The production file is a template: you fill it at work, with the prompt in the kit's `copilot-prompts.md`.

## Exercise: Lab 2, a disposable lab machine {#ph-lab-2-m1}
*About 10 minutes. Not run by the authors. A disposable Windows Server 2025 machine, never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Download Gitea and check its hash
$m = Get-Content -Raw .\manifest\release-manifest.json | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path C:\FMWLabs\downloads | Out-Null
$pin = $m.components | Where-Object id -EQ 'gitea'
Invoke-WebRequest -Uri $pin.url -OutFile C:\FMWLabs\downloads\gitea.exe -UseBasicParsing
(Get-FileHash -Algorithm SHA256 -LiteralPath C:\FMWLabs\downloads\gitea.exe).Hash.ToLower() -eq $pin.sha256

# Step 2: Download URL Rewrite and check its hash and signer
$pin = $m.components | Where-Object id -EQ 'urlrewrite'
Invoke-WebRequest -Uri $pin.url -OutFile C:\FMWLabs\downloads\rewrite_amd64_en-US.msi -UseBasicParsing
(Get-FileHash -Algorithm SHA256 -LiteralPath C:\FMWLabs\downloads\rewrite_amd64_en-US.msi).Hash.ToLower() -eq $pin.sha256
Get-AuthenticodeSignature -FilePath C:\FMWLabs\downloads\rewrite_amd64_en-US.msi | Select-Object Status, @{ n = 'Signer'; e = { $_.SignerCertificate.Subject.Split(',')[0] } }

# Step 3: Back it out
Remove-Item -Recurse -Force C:\FMWLabs\downloads
```

:::

<!-- labs:end -->

You download two of the pinned binaries on the machine you'll build the lab host on in Module 2, and check them against the manifest, as the build does before it installs anything.

- **You need:** a disposable Windows Server 2025 machine with internet access, local administrator rights and the kit unzipped as in [Get the code](index.md#get-the-code).
- **You'll replace:** nothing.

1. **Download Gitea and check its hash.** In Windows PowerShell 5.1, from `C:\FMWLabs\platform-host-code\platform-host`:

    ```powershell
    $m = Get-Content -Raw .\manifest\release-manifest.json | ConvertFrom-Json
    New-Item -ItemType Directory -Force -Path C:\FMWLabs\downloads | Out-Null
    $pin = $m.components | Where-Object id -EQ 'gitea'
    Invoke-WebRequest -Uri $pin.url -OutFile C:\FMWLabs\downloads\gitea.exe -UseBasicParsing
    (Get-FileHash -Algorithm SHA256 -LiteralPath C:\FMWLabs\downloads\gitea.exe).Hash.ToLower() -eq $pin.sha256
    ```

    The last line prints `True`. `False` means the file isn't the pinned release: don't install it.

2. **Download URL Rewrite and check its hash and signer:**

    ```powershell
    $pin = $m.components | Where-Object id -EQ 'urlrewrite'
    Invoke-WebRequest -Uri $pin.url -OutFile C:\FMWLabs\downloads\rewrite_amd64_en-US.msi -UseBasicParsing
    (Get-FileHash -Algorithm SHA256 -LiteralPath C:\FMWLabs\downloads\rewrite_amd64_en-US.msi).Hash.ToLower() -eq $pin.sha256
    Get-AuthenticodeSignature -FilePath C:\FMWLabs\downloads\rewrite_amd64_en-US.msi | Select-Object Status, @{ n = 'Signer'; e = { $_.SignerCertificate.Subject.Split(',')[0] } }
    ```

    The hash line prints `True`, and the signature line prints `Valid` and `CN=Microsoft Corporation`, as the build's own download did in the guide's [release manifest](../../books/guides/platform-host-implementation.md#release-manifest) section.

3. **Back it out.** The builder downloads its own copies, so remove these:

    ```powershell
    Remove-Item -Recurse -Force C:\FMWLabs\downloads
    ```

## Knowledge check (5 minutes)

1. Why is a hot standby not built until a decision is recorded?
    a. Gitea can't run on two servers.
    b. A standby that accepts commits is a second writer, which would split the one authoritative record; WD-178 allows a hot standby only with witness-gated failover, designed and recorded first.
    c. Azure Arc doesn't support two hosts.

2. Appendix B's list of interfaces is closed. What does that mean for the check?
    a. Anything the host does that isn't on the list is a finding.
    b. The list can't be changed.
    c. Only the six families are checked; anything else is ignored.

3. Microsoft publishes no hash for URL Rewrite. How does the manifest pin it?
    a. It doesn't; only Gitea and Git are pinned.
    b. It records the SHA-256 of a download whose Microsoft Authenticode signature was valid, and the build checks both the hash and the signer.
    c. By version number alone.

4. In the lab settings, Gitea runs as Local System. Why?
    a. Local System is the production design.
    b. The lab machine has no domain, so it can't use the gMSA; production's settings expect `CORP\gmsa-fmpgitea$`, and the check compares the service with whichever file it's given.
    c. Gitea refuses to run as a gMSA.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** See Unit 1 and the guide's [hot standby](../../books/guides/platform-host-implementation.md#hot-standby) note.
2. **a.** See Unit 2.
3. **b.** See Unit 3 and the guide's [release manifest](../../books/guides/platform-host-implementation.md#release-manifest).
4. **b.** See Lab 1, Step 3, and the guide's [What the lab proved](../../books/guides/platform-host-implementation.md#what-the-lab-proved).
:::

## Summary (2 minutes)

You read the three lists the host is built from: Appendix B's interfaces, the access request and the release manifest. You checked downloads against the manifest and saw where the lab's expectations differ from production's. **Evidence an ISSO keeps from this module:** the approved access request with its change record, and the release manifest's version in the repository, reviewed as a change.

::: {.callout-tip}
## Continue the path
[Learning path](index.md) · [Next: Module 2, Building the lab host →](02-building-the-lab-host.md)
:::
