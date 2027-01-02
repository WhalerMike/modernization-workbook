---
title: "Module 2: Building the lab host"
description: "The guide's seven build milestones, M-001 to M-007, in the order Book 00 sets them: the server, folders, firewall and TLS; IIS, Gitea and the reverse proxy; directory and Entra sign-in; the organization and the mirror; branch protection and webhooks; and Azure Arc, with what the lab can and can't prove. Lab 1 builds the host's single-host profile on a disposable Windows Server 2025 machine with the kit's own builder, or in a fork's GitHub Actions workflow; Lab 2 runs the read-only validation of the milestones the lab can't build on a test host in your own forest. About 35 minutes, plus the build, with a knowledge check."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 00"
series-order: 2
review-status: approved
reviewed-sha256: 7e38b7cc08270d5a4d183dd19ce15994336a5a3fb7cd611ae3c46ff9ef31053c
last-reviewed: 2027-01-01
---
# Module 2: Building the lab host {.unnumbered}

*Part of the [Platform Host learning path](index.md). The guide's [Steps 1 to 7](../../books/guides/platform-host-implementation.md#step-1). About 35 minutes, plus the build.*

![The module in one picture.](../../images/diagrams/training/art/tr-ph-02-opening.png){#fig-tr-ph-02-opening fig-alt="Build It on a Server You Can Throw Away: Module 2. Seven steps. The lab can show some of them, not all. You can try these here: On one test server. The web server and Gitea; The teams and the copy; The rules for changes. These need the real thing: A domain, a tenant, a subscription. Sign in with AD; Sign in with Entra; Azure Arc. Gitea's web pages sit behind the web server: Nobody can open them straight from the network."}

## Introduction (2 minutes)

[Book 00, Chapter 08](../../books/b00-orientation/08-pre-flight-and-assessment.md#seven-build-milestones) sets seven build milestones, M-001 to M-007, each with an owner and a gate. The guide gives one step per milestone. The kit's builder runs the steps a disposable machine can prove, in their lab form, and the GitHub Actions workflow runs the same builder on a fresh Windows Server 2025 runner every time the kit changes. In this module you build that lab host yourself and learn which milestones only your own forest and tenant can prove.

**The federal requirement.** The full table is the guide's [Federal requirements and KSIs, by step](../../books/guides/platform-host-implementation.md#requirements).

| Requirement | KSI | Evidence |
|---|---|---|
| SC-7 and SC-7(5): two published ports; inbound blocked by default | KSI-CNA-MAT, KSI-CNA-RNT (SC-7(5)) | The firewall profiles and rules (PH-02) |
| SC-8 and SC-12: the enterprise certificate; TLS 1.0 and 1.1 off | KSI-SVC-SIN, KSI-SVC-ASM | The certificate and protocol settings (PH-03) |
| AC-6 and IA-5: the service runs as the gMSA, not a person | KSI-IAM-ELP, KSI-IAM-SNU | The service's account against `RUN_USER` (PH-07) |
| CM-6 and AC-3: Gitea's settings as approved; sign-in required | KSI-SVC-ACM, KSI-IAM-ELP | `app.ini` against the settings file (PH-06) |

## Learning objectives (1 minute)

After this module, you'll be able to:

- list the seven milestones and the step of the guide that builds each;
- build the host's single-host profile on a disposable machine and read the builder's output;
- explain why the Default Web Site is stopped, why Gitea listens only on loopback, and why ARR's host rewrite is off;
- say why a refused push to a protected branch shows "Internal Server Error" and where to read the reason;
- name the milestones the lab can't prove, and validate them on a test host in your own forest.

## Prerequisites (1 minute)

- [Module 1](01-one-host-built-from-a-list.md).
- For Lab 1: a disposable Windows Server 2025 machine, as the path's [Prerequisites](index.md#prerequisites) say, with the kit unzipped as in [Get the code](index.md#get-the-code). Or, instead, a fork of this repository on GitHub and the GitHub CLI.

## Unit 1: The server, folders and firewall (M-001) (6 minutes)

Read the guide's [Step 1](../../books/guides/platform-host-implementation.md#step-1). The host joins the domain in its own OU, takes the agency's baseline, and installs and tests the gMSA that the pipeline created. Its folders give no write to broad principals; TLS 1.0 and 1.1 are set off explicitly, so the setting is visible to the check and to an assessor; and the firewall publishes 443 and 2222 to the agency network and WinRM over HTTPS to the admin subnet only.

## Unit 2: IIS, Gitea and the reverse proxy (M-002) (8 minutes)

Read the guide's [Step 2](../../books/guides/platform-host-implementation.md#step-2). Gitea listens on `127.0.0.1:3000`, so only IIS reaches it; IIS answers on 443 with one catch-all, stop-processing rule to loopback. The Default Web Site is stopped and won't start again, so nothing answers on 80. ARR's reverse rewrite of the host in response headers is off, or redirects send browsers to `127.0.0.1:3000`. Note the warning under the smoke test: a refused push to a protected branch reaches the client as "Internal Server Error", and Gitea's own log says why. Tell contributors to sign their commits before the first push.

## Unit 3: Sign-in, the organization, governance and Arc (M-003 to M-007) (8 minutes)

Read the guide's [Steps 3 to 7](../../books/guides/platform-host-implementation.md#step-3). Directory sign-in (M-003) and Entra sign-in (M-004) need a domain and a tenant, and Azure Arc (M-007) needs a subscription, so the lab doesn't build them and the guide marks them *not run in the lab*. The organization, teams and pull mirror (M-005) and branch protection and webhooks (M-006) the lab does build. The mirror is a quarantine copy: its syncs never pass through the receive hooks, so canon moves into the authoritative repository only by a reviewed push or pull request.

## Exercise: Lab 1, a disposable lab host {#ph-lab-1-m2}
*About 30 minutes, mostly downloads. A disposable Windows Server 2025 machine, never production.*

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Build it
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\lab\Build-PhLabHost.ps1

# Step 2: See what it left for the check
Get-ChildItem C:\FMPLab\state | Select-Object Name
Get-CimInstance -ClassName Win32_Service -Filter "Name='gitea'" | Select-Object Name, StartName, State, StartMode

# Step 3: Reach Gitea through IIS
(Invoke-WebRequest -Uri https://git.fmp.lab.contoso.test/api/healthz -SkipCertificateCheck).StatusCode
(Invoke-WebRequest -Uri https://git.fmp.lab.contoso.test/api/v1/version -SkipCertificateCheck -SkipHttpErrorCheck).StatusCode

# After the steps
gh workflow run platform-host-lab.yml --repo <your-fork>
gh run list --workflow platform-host-lab.yml --repo <your-fork> --limit 1
gh run watch <run-id> --repo <your-fork>
gh run download <run-id> --repo <your-fork> --name platform-host-lab --dir C:\FMWLabs\results\platform-host-lab
Get-Content C:\FMWLabs\results\platform-host-lab\console\01-build.txt
```

:::

<!-- labs:end -->

You build the host's single-host profile (SQLite, no database server) with the kit's builder. It changes the machine it runs on, and you throw the machine away afterwards. If you have no machine to spare, do the steps in **Lab 1 in a fork** below instead: they run the same builder on a GitHub-hosted runner.

- **You need:** the disposable machine with internet access, local administrator rights and the kit unzipped as in [Get the code](index.md#get-the-code); PowerShell 7.6 installed on it for Step 3 and for Module 3.
- **You'll replace:** nothing.

1. **Build it.** In Windows PowerShell 5.1, run as administrator, from `C:\FMWLabs\platform-host-code\platform-host`:

    ```powershell
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\lab\Build-PhLabHost.ps1
    ```

    The builder checks every download against the manifest before it installs anything. The same builder printed this on the workflow's runner on November 26, 2026 (the parts the guide quotes, in order):

    ```text
    == M-001 (lab): folders, ACLs, firewall, TLS protocols
      C:\FMPLab: Gitea, GitRepos, Backups and state readable only by Administrators and SYSTEM
      TLS 1.0 and 1.1 server Enabled = 0 (Windows Server 2025 has them off already; the value makes it explicit)
      Firewall: every profile on, inbound blocked by default; allow 443 and 2222
      OpenSSH Server (sshd) was running: stopped and disabled, so nothing answers on 22
      hosts: git.fmp.lab.contoso.test -> 127.0.0.1
    == M-002 (lab): IIS, URL Rewrite, ARR
      Install-WindowsFeature Web-Server, Web-WebSockets, Web-Http-Logging, Web-Filtering, Web-Scripting-Tools: Success
      IIS URL Rewrite 2.1 (x64) 2.1: SHA-256 37342ff2f585f263f34f48e9de59eb1051d61015a8e967dbde4075716230a32a (matches the manifest); signature Valid, CN=Microsoft Corporation
      IIS Application Request Routing 3.0 (x64) 3.0: SHA-256 fb61fdb7101795a34d5129cb37eee43ab675c7ed76ba3a3b23b039d8c90c2a4b (matches the manifest); signature Valid, CN=Microsoft Corporation
      URL Rewrite and ARR installed
    == M-002 (lab): Gitea as a Windows service (SQLite profile)
      git: git version 2.56.1.windows.1
      Gitea 28.4.0: SHA-256 f67cfc9179dbcf43d730622df5006ee2fa64f626422c734cea89af50f7ad7cc3 (matches the manifest)
      app.ini written (53 lines; secrets generated by gitea generate secret)
      database created: C:\FMPLab\Gitea\data\gitea.db
      service gitea: running as LocalSystem, delayed automatic start; /api/healthz answers 200
    == M-002 (lab): the reverse proxy site
      site FMPReverseProxy on 443 (git.fmp.lab.contoso.test), certificate 80FAFE3ED3DF... RSA 4096; ARR proxy on, no host rewrite; HSTS; hourly W3C log
      https://git.fmp.lab.contoso.test/api/healthz through IIS: 200
    == M-005 (lab): administrator, organization, teams, pull mirror
      lab-admin created; tokens lab-build (write) and interface-check (read:admin,read:repository)
      organization fmp; teams Stewards, Contributors, Readers; repository fmp/canon; pull mirror fmp/fmp-upstream from https://github.com/octocat/Hello-World.git (15m)
    == M-006 (lab): branch protection and a webhook
      main protected (no direct push, signed commits, one approval); webhook to drift.fmp.lab.contoso.test
    == Nightly backup (lab): gitea dump
      gitea-dump-20261126T055238Z.zip: 21723 KB; Gitea stopped for the dump and started again

    Lab host built: https://git.fmp.lab.contoso.test (Gitea 28.4.0, SQLite). Throw the machine away when you're done.
    ```

    Your hashes and file names match where the manifest pins them; the certificate thumbprint, the dump's time and its size differ. A run stops with a message naming the file if a download's hash or signer doesn't match.

2. **See what it left for the check.** The builder wrote the check's token where only Administrators and SYSTEM can read it:

    ```powershell
    Get-ChildItem C:\FMPLab\state | Select-Object Name
    Get-CimInstance -ClassName Win32_Service -Filter "Name='gitea'" | Select-Object Name, StartName, State, StartMode
    ```

    The first lists `check-token.txt` and `lab-admin.txt`; the second shows `gitea`, `LocalSystem`, `Running` and `Auto`.

3. **Reach Gitea through IIS.** In PowerShell 7.6, which can skip the self-signed certificate's check for this one call:

    ```powershell
    (Invoke-WebRequest -Uri https://git.fmp.lab.contoso.test/api/healthz -SkipCertificateCheck).StatusCode
    (Invoke-WebRequest -Uri https://git.fmp.lab.contoso.test/api/v1/version -SkipCertificateCheck -SkipHttpErrorCheck).StatusCode
    ```

    The first prints `200`. The second prints `403`: the host refuses even an anonymous read of its version (`REQUIRE_SIGNIN_VIEW`), the same call the check's Gitea snapshot makes for PH-10.

Keep the machine: Modules 3 and 4 use it. When you finish the path, throw it away.

### Lab 1 in a fork {#ph-lab-1-m2-fork}

If you have no machine to spare, run the `Platform host lab` workflow in your own fork of this repository. It builds the same lab host on a fresh GitHub-hosted Windows Server 2025 runner, runs the check, and uploads the output as the `platform-host-lab` artifact. Run these in a terminal with the [GitHub CLI](https://cli.github.com/) signed in to your account; `<your-fork>` is `<your-account>/modernization-workbook`.

```powershell
gh workflow run platform-host-lab.yml --repo <your-fork>
gh run list --workflow platform-host-lab.yml --repo <your-fork> --limit 1
gh run watch <run-id> --repo <your-fork>
gh run download <run-id> --repo <your-fork> --name platform-host-lab --dir C:\FMWLabs\results\platform-host-lab
Get-Content C:\FMWLabs\results\platform-host-lab\console\01-build.txt
```

`<run-id>` is the number the second command prints. The last command prints the build's output, as in Step 1. A workflow run in your fork uses your account's Actions minutes.

## Exercise: Lab 2, a test host in your forest {#ph-lab-2-m2}
*About 15 minutes. Not run by the authors. A test host in a test forest, never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: The gMSA (M-001)
Test-ADServiceAccount -Identity 'gmsa-fmpgitea$'
Get-CimInstance -ClassName Win32_Service -Filter "Name='gitea'" | Select-Object Name, StartName, State

# Step 2: The sign-in sources (M-003, M-004)
& D:\Gitea\gitea.exe --config D:\Gitea\custom\conf\app.ini --work-path D:\Gitea admin auth list

# Step 3: Azure Arc (M-007)
& "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" show
```

:::

<!-- labs:end -->

You validate the milestones the lab can't build, read-only, on a test host your team built from the guide's Steps 1 to 7 in a test forest and test tenant. Nothing here changes the host.

- **You need:** the test host, a local administrator account on it, and Gitea's paths as the guide gives them (`D:\Gitea`).
- **You'll replace:** nothing.

1. **The gMSA (M-001).** In Windows PowerShell 5.1:

    ```powershell
    Test-ADServiceAccount -Identity 'gmsa-fmpgitea$'
    Get-CimInstance -ClassName Win32_Service -Filter "Name='gitea'" | Select-Object Name, StartName, State
    ```

    The first prints `True`; the second shows `StartName` as `CORP\gmsa-fmpgitea$`.

2. **The sign-in sources (M-003, M-004):**

    ```powershell
    & D:\Gitea\gitea.exe --config D:\Gitea\custom\conf\app.ini --work-path D:\Gitea admin auth list
    ```

    It lists the LDAPS source and the Entra ID OpenID Connect source, each active.

3. **Azure Arc (M-007):**

    ```powershell
    & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" show
    ```

    `Agent Status` reads `Connected`, in resource group `rg-fmp-governance`.

4. **Back it out.** Nothing to back out: every step only reads.

## Knowledge check (5 minutes)

1. Why does Gitea listen on `127.0.0.1:3000`?
    a. Port 3000 is faster.
    b. So only IIS reaches it: TLS, the access log and the request limits all sit in IIS, and nothing on the network talks to Gitea directly.
    c. Gitea can't listen on 443.

2. A contributor's push to the protected `main` fails with "Internal Server Error". Where do you look first?
    a. The client's Git output.
    b. Gitea's own log on the host, which names the unverified commit; `main` requires signed commits.
    c. The IIS log.

3. Which milestones does the lab not build?
    a. M-001 and M-002.
    b. M-003, M-004 and M-007: directory sign-in, Entra sign-in and Azure Arc need a domain, a tenant and a subscription.
    c. M-005 and M-006.

4. The mirror `fmp/fmp-upstream` syncs every 15 minutes. Can its commits become canon directly?
    a. Yes, the mirror is canon.
    b. No. The mirror is a quarantine copy whose syncs skip the receive hooks; canon moves only by a reviewed push or pull request from it.
    c. Only on weekends.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** See Unit 2 and the guide's [Step 2](../../books/guides/platform-host-implementation.md#step-2).
2. **b.** See Unit 2 and the smoke test under the guide's [Step 2](../../books/guides/platform-host-implementation.md#step-2).
3. **b.** See Unit 3 and the guide's [What the lab proved](../../books/guides/platform-host-implementation.md#what-the-lab-proved).
4. **b.** See Unit 3 and the guide's [Step 5](../../books/guides/platform-host-implementation.md#step-5).
:::

## Summary (2 minutes)

You built the host's single-host profile from the manifest, reached Gitea only through IIS, and validated the milestones a lab can't build on a test host in your own forest. **Evidence an ISSO keeps from this module:** the builder's console output (or the workflow's artifact) for the lab; for the test or production host, each milestone's gate record from Book 00, Chapter 08, with `Test-ADServiceAccount`, `admin auth list` and `azcmagent show` output.

::: {.callout-tip}
## Continue the path
[← Previous: Module 1](01-one-host-built-from-a-list.md) · [Learning path](index.md) · [Next: Module 3, The interface check →](03-the-interface-check.md)
:::
