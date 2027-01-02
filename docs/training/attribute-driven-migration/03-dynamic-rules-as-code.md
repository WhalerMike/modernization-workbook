---
title: "Attribute-Driven Migration, Module 3: Keep Dynamic Rules as Code"
subtitle: "Write each dynamic group as a reviewed file with tests, lint it for the guards every user rule needs, show whom a change adds and removes, and pause and resume safely in an incident"
description: "Module 3 of the Attribute-Driven Migration learning path. You learn what Learn's dynamic membership samples leave to you, the rule library's one file per group, the offline evaluator, the linter's guards, the shadow diff and the pause manifest, then lint Book 03's rule table, evaluate a rule, and break a rule on purpose. Guide Gate 4; Book 19, Chapter 04."
research-status: draft
research-type: training module
research-book: "Book 19"
series-order: 3
date-modified: 2026-11-02
review-status: approved
reviewed-sha256: 3a26cd8aca2f74623e00275905b0691442fa024e1b35a65facb8eb1d11e12cd2
last-reviewed: 2026-12-02
---
# Attribute-Driven Migration, Module 3: Keep Dynamic Rules as Code {.unnumbered}

**Learning path:** [Building the Attribute-Driven Migration](index.md) · Module 3 of 10 · 50 minutes · Guide [Gate 4](../../books/guides/attribute-driven-migration-implementation.md#gate-4-the-dynamic-group-library-and-administrative-units) · Workbook [Chapter 04](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md)

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_ADM_Module_3.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_ADM_Module_3_Narrated) (about 14 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_ADM_Module_3_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-adm-module-3/Training_ADM_Module_3_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-adm-module-3/Training_ADM_Module_3_Narrated.vtt).

**Also:** the chapter's narrated tour, about 11 minutes: [▶ Watch](../../presentations/watch.html?v=DW_ADM_04_Dynamic_Rules_Narrated).

![The module in one picture.](../../images/diagrams/training/art/tr-adm-03-opening.png){#fig-tr-adm-03-opening fig-alt="Keep Group Rules in Files: Module 3. One small edit can remove hundreds of people. Step 1, Write the rule in a file: With an owner. Step 2, Test it on real cases: Who should match? Who should not? Step 3, See who changes: Before it counts. Step 4, Someone says yes: Then it goes live. In trouble? You can pause rules. Keep a list, so you know which to start again."}

## Unit 1: Introduction

*5 minutes, with the objectives and prerequisites*

Gate 4 replaces "who sits under the Finance branch" with "who carries the Finance code." A dynamic rule is access policy: one edit can remove hundreds of people at once. So the guide asks for every rule on codes, with guards, tested against named users and shadowed before it grants anything. In this module you keep the rules as files in Git, with tests and a linter, and you see what Learn's incident samples do when a group was paused on purpose.

**The federal requirement.** A rule change is a configuration change, and its review is the evidence. From [Chapter 04's table](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#federal-requirements-and-evidence):

| Requirement | KSI | Evidence the ISSO keeps |
|---|---|---|
| AC-2; AC-3: the guards keep disabled accounts and guests out | KSI-IAM-ELP | The rule library and its fixture, in the repository |
| CM-3; CM-4 Impact Analyses: every rule passes its tests, and each change's adds and removes are listed | KSI-CMT-VTD; KSI-CMT-LMC | The pull request, with `out/check-results.json` |
| CM-3(2) Testing, Validation, and Documentation of Changes: a broken rule fails the check | KSI-CMT-VTD | The pull request's check run |
| CM-3: the incident pause records each state first, and the resume touches only what it paused (Lab 2) | KSI-CMT-LMC | `drill-manifest.json`, with the incident or drill record |
| AC-6: the session asks only for what creating groups and evaluating rules need (Lab 2) | KSI-IAM-ELP | The Entra sign-in and audit logs |

: Chapter 04's requirements, KSIs and evidence for this module {.striped .hover}

Key Security Indicators are FedRAMP 20x indicators for cloud service providers. The agency authorizes its own system and lines this evidence up with what its providers report against them; it doesn't report KSIs itself ([Book 00, Appendix B](../../books/b00-orientation/appendix-b-engagement-archetype.md)). Which output supports which control is the program's reading *(design guidance)*.

### Learning objectives

In this module, you'll:

- Describe what Learn's pause and resume samples do well, and what they leave to you.
- Write a rule as one file with an owner and tests.
- Explain the guards the linter enforces, and why it works on the parsed rule.
- Run the pull request check and read its shadow diff.
- Explain how the pause manifest keeps a resume from turning on a group paused on purpose.

### Prerequisites

- [Module 2](02-a-validation-kit-check.md), for how the VK-DG checks Gate 4 names are built.
- Optional: [Microsoft Automation, Module 2](../ms-automation-entra.md), for groups and membership through Graph.
- PowerShell 7.1 or later and Pester 5, and Git for Windows: step 3 compares the library with a git commit.

## Unit 2: The gate and what Learn's samples leave to you

*8 minutes*

Every governed rule uses one of two patterns, requires `accountEnabled`, excludes guests, and reads codes, never display names. Learn's dynamic membership processing samples (pause [all](https://learn.microsoft.com/entra/identity/users/scripts/powershell-pause-all-dynamic-membership), [all except some](https://learn.microsoft.com/entra/identity/users/scripts/powershell-pause-all-except-dynamic-membership) or [specific](https://learn.microsoft.com/entra/identity/users/scripts/powershell-pause-specific-dynamic-membership) collections; resume the [noncritical](https://learn.microsoft.com/entra/identity/users/scripts/powershell-resume-noncritical-dynamic-membership) or [specific critical](https://learn.microsoft.com/entra/identity/users/scripts/powershell-resume-specific-critical-dynamic-membership) ones) pause and resume groups in an incident, but record nothing about what they paused, and resume a group that was held for review. Read:

- The guide's [Gate 4](../../books/guides/attribute-driven-migration-implementation.md#gate-4-the-dynamic-group-library-and-administrative-units), steps 1 to 6.
- [Chapter 04: where the rules sit](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#where-the-rules-sit).
- [Chapter 04: what Learn's samples leave to you](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#what-they-leave-to-you).

![The derivation chain from Book 03, Chapter 10: the rules this module keeps as code turn the codes HR sets into dynamic group membership and entitlements, and privileged access takes only eligibility from HR.](../../images/diagrams/b03-hr-identity/art/ch10-derivation-chain.png){#fig-ch10-derivation-chain fig-alt="A chain in one direction. The personnel record holds standard attributes and the action that set them. Stamped attributes carry codes in native and extension attributes. Dynamic groups use rules, so nobody joins by hand. Entitlements follow: applications, access packages and Conditional Access. Privileged access is separate: HR decides eligibility only, never standing access, through assigned groups and PIM."}

## Unit 3: The library, the linter, the shadow diff and the pause

*10 minutes*

Each group is a JSON file with an owner, a `critical` flag and tests that name members of a fictional population. The linter applies eleven rules on the parsed rule, because a guard inside an `-or` protects nothing. The pull request check lints, tests and lists each changed rule's adds and removes. The pause manifest records every collection's state before an incident pause. Read:

- [One file per group](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#one-file-per-group).
- [Lint](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#lint).
- [The shadow diff](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#the-shadow-diff).
- [The pause manifest](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#the-pause-manifest).

![Why the pause manifest matters.](../../images/diagrams/training/art/tr-adm-03-paused-on-purpose.png){#fig-tr-adm-03-paused-on-purpose fig-alt="Paused on Purpose: Do not wake it up by mistake. 'Start them all again': Every rule wakes up. Also the one we paused; Because it was wrong. Use the list: Only the right ones wake up. The list says who paused it; And why. Write the list when you pause: Not after."}

## Unit 4: Exercise: Lab 1 (fixtures, no tenant)

*20 minutes*

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\attribute-driven-migration-code\dynamic-rules

$Run = "C:\FMWLabs\results\attribute-driven-migration-03-dynamic-rules-as-code\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Lint Book 03's rule table
Import-Module ./powershell/DynamicRules.psm1
Get-Content ./tests/fixtures/book03-patterns.json -Raw | ConvertFrom-Json |
    ForEach-Object { Test-DrRule -Rule $_.membershipRule -Kind $_.kind -Group $_.pattern } |
    ForEach-Object { "$($_.Severity) $($_.Rule) $($_.Group): $($_.Issue)" }

# Step 2: Evaluate a rule against the population
$pop = Get-Content ./tests/fixtures/population.json -Raw | ConvertFrom-Json
Get-DrMembers -Population $pop -Rule '(user.accountEnabled -eq true) -and (user.userType -eq "Member") -and (user.extensionAttribute10 -eq "FIN-LED")'

# Step 3: Run the pull request check
Copy-Item -Recurse ./rules "$Run\rules"
git -C $Run init -q
git -C $Run add rules
git -C $Run -c user.name=lab -c user.email=lab@example.invalid commit -q -m "Rules as unzipped"
pwsh ./powershell/Invoke-DrLibraryCheck.ps1 -Library "$Run\rules" -BaseRef HEAD -OutputPath "$Run\check"
$LASTEXITCODE

# Step 4: Break a rule on purpose
$f = "$Run\rules\fin-led-not-contractors.json"
(Get-Content -Raw $f).Replace(' -and (user.extensionAttribute11 -ne null)', '') | Set-Content -NoNewline $f

# Step 4: Break a rule on purpose
pwsh ./powershell/Invoke-DrLibraryCheck.ps1 -Library "$Run\rules" -BaseRef HEAD -OutputPath "$Run\check-broken"
$LASTEXITCODE

# Step 4: Break a rule on purpose
(Get-Content -Raw $f).Replace('-ne \"CTR\")"', '-ne \"CTR\") -and (user.extensionAttribute11 -ne null)"') | Set-Content -NoNewline $f
git -C $Run status --short rules

# Step 5: Run the tests
Invoke-Pester ./tests

# Step 6: List your runs
Get-ChildItem C:\FMWLabs\results\attribute-driven-migration-03-dynamic-rules-as-code\lab1 -Name
```

:::

<!-- labs:end -->

You lint Book 03's rule table, evaluate a rule, run the pull request check and break a rule on purpose. These are the steps of [Chapter 04, Lab 1](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#lab-1-fixtures-no-tenant), which explains each result.

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\attribute-driven-migration-code\dynamic-rules
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\attribute-driven-migration-03-dynamic-rules-as-code\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\attribute-driven-migration-03-dynamic-rules-as-code\lab1\<run>
```

The run's date is only the folder's name. The rules and the population fixture stay the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/attribute-driven-migration-code/dynamic-rules`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. Steps 3 and 4 also need Git for Windows (`git --version` prints its version). In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Lint Book 03's rule table.**

   ```powershell
   Import-Module ./powershell/DynamicRules.psm1
   Get-Content ./tests/fixtures/book03-patterns.json -Raw | ConvertFrom-Json |
       ForEach-Object { Test-DrRule -Rule $_.membershipRule -Kind $_.kind -Group $_.pattern } |
       ForEach-Object { "$($_.Severity) $($_.Rule) $($_.Group): $($_.Issue)" }
   ```

   Expected output:

   ```text
   Finding DR-05 Legal employer: Rule reads a display-name attribute instead of a coded slot
   Info DR-03 Direct reports: Direct reports rule: Learn says it cannot be combined with other rules, so it carries no guards; the group must not grant access on its own
   ```

   Two rows: `DR-05` flags a display-name attribute instead of a coded slot.

2. **Evaluate a rule against the population.**

   ```powershell
   $pop = Get-Content ./tests/fixtures/population.json -Raw | ConvertFrom-Json
   Get-DrMembers -Population $pop -Rule '(user.accountEnabled -eq true) -and (user.userType -eq "Member") -and (user.extensionAttribute10 -eq "FIN-LED")'
   ```

   Expected output:

   ```text
   u01
   u02
   u06
   u08
   u09
   ```

   The guards keep out `u04` (disabled) and `u05` (a guest).

3. **Run the pull request check.** The check compares the rules with a git commit, and the zip has no history, so the first four commands copy the rules into this run's folder, make that folder a git repository and commit the rules as they are. The check reads the copy and writes its results to `$Run\check`; the last command prints its exit code.

   ```powershell
   Copy-Item -Recurse ./rules "$Run\rules"
   git -C $Run init -q
   git -C $Run add rules
   git -C $Run -c user.name=lab -c user.email=lab@example.invalid commit -q -m "Rules as unzipped"
   pwsh ./powershell/Invoke-DrLibraryCheck.ps1 -Library "$Run\rules" -BaseRef HEAD -OutputPath "$Run\check"
   $LASTEXITCODE
   ```

   Expected output (the check prints a blank line first):

   ```text
   6 rule(s); 0 finding(s), 0 warning(s); 0 changed file(s)
   0
   ```

   Exit code 0: the check passed.

4. **Break a rule on purpose.** This deletes the empty-slot clause from one rule in your copy:

   ```powershell
   $f = "$Run\rules\fin-led-not-contractors.json"
   (Get-Content -Raw $f).Replace(' -and (user.extensionAttribute11 -ne null)', '') | Set-Content -NoNewline $f
   ```

   Run the check again:

   ```powershell
   pwsh ./powershell/Invoke-DrLibraryCheck.ps1 -Library "$Run\rules" -BaseRef HEAD -OutputPath "$Run\check-broken"
   $LASTEXITCODE
   ```

   Expected: a table with two rows, `Info DR-10` and `Finding DR-11` (its text wraps to fit your window), then these last three lines:

   ```text
   fin-led-not-contractors.json (changed): adds u06; removes
   6 rule(s); 1 finding(s), 0 warning(s); 1 changed file(s)
   2
   ```

   Exit code 2. The linter notes `DR-10`, the test for `u06` fails (`DR-11`), and the shadow diff shows the change adds `u06`. Put the clause back:

   ```powershell
   (Get-Content -Raw $f).Replace('-ne \"CTR\")"', '-ne \"CTR\") -and (user.extensionAttribute11 -ne null)"') | Set-Content -NoNewline $f
   git -C $Run status --short rules
   ```

   Expected: no output from `git status`; the copy is as you committed it.

5. **Run the tests.**

   ```powershell
   Invoke-Pester ./tests
   ```

   Expected: a `[+]` line for the test file, with its time, then `Tests completed in` and the time it took, then this last line:

   ```text
   Tests Passed: 56, Failed: 0, Skipped: 1, Inconclusive: 0, NotRun: 0
   ```

   The skipped test compares the rule table with Book 03's page, which is in a clone of the repository, not in the zip; in a clone, all 57 pass.

6. **List your runs.**

   <!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

   Nothing to clean up: the kit's folder is as you unzipped it, and this run's results, its copy of the rules and its git history stay in `$Run`. List every run you've made of this lab:

   ```powershell
   Get-ChildItem C:\FMWLabs\results\attribute-driven-migration-03-dynamic-rules-as-code\lab1 -Name
   ```

   Expected output: one line per run, oldest first, the last one this run:

   ```text
   <run>
   ```

   <!-- lab-setup:end -->

**Check your work:** for any rule change, you can say which guard it needs, whom it adds and removes, and what an incident pause would do to it.

## Unit 5: Exercise: Lab 2 (your test tenant)

*Not timed. Not run by the authors.*

Sign in to the right cloud with the least you need, create the library's groups paused, compare the offline evaluator with Graph's beta evaluator for every test, turn processing on and shadow-diff live with VK-DG-04, and drill an incident pause and resume. Follow [Chapter 04, Lab 2](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#lab-2-test-tenant).

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 04, Lab 2](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Sign in to the right cloud with the least you need
Connect-MgGraph -Scopes 'Group.ReadWrite.All', 'User.Read.All' -Environment <environment>
Import-Module ./powershell/DynamicRules.psm1

# Step 2: Create the groups from the library
$lib = Get-DrLibrary -Path ./rules
$groups = foreach ($r in $lib) {
    New-MgGroup -DisplayName $r.displayName -MailNickname $r.mailNickname -MailEnabled:$false -SecurityEnabled `
        -GroupTypes @('DynamicMembership') -MembershipRule $r.membershipRule -MembershipRuleProcessingState 'Paused'
}

# Step 3: Compare the offline evaluator with Graph's
$memberIds = @{ u01 = '<object-id-u01>'; u02 = '<object-id-u02>'; u03 = '<object-id-u03>'; u04 = '<object-id-u04>'
    u05 = '<object-id-u05>'; u06 = '<object-id-u06>'; u07 = '<object-id-u07>'
    d01 = '<object-id-d01>'; d02 = '<object-id-d02>'; d03 = '<object-id-d03>' }
foreach ($r in $lib) { foreach ($test in $r.tests) {
    $body = @{ memberId = $memberIds[$test.member]; membershipRule = $r.membershipRule } | ConvertTo-Json
    $got = (Invoke-MgGraphRequest -Method POST -Uri '/beta/groups/evaluateDynamicMembership' -Body $body -ContentType 'application/json').membershipRuleEvaluationResult
    if ($got -ne $test.expected) { "$($r.file) $($test.member): Graph says $got, expected $($test.expected)" }
} }

# Step 4: Turn processing on and shadow-diff live
foreach ($g in $groups) { Update-MgGroup -GroupId $g.Id -MembershipRuleProcessingState 'On' }

# Step 4: Turn processing on and shadow-diff live
$id = @{}; foreach ($g in $groups) { $id[$g.DisplayName] = $g.Id }
$current = $id[($lib | Where-Object file -EQ 'fin-led-all.json').displayName]
$proposed = $id[($lib | Where-Object file -EQ 'fin-led-employees.json').displayName]
New-Item -ItemType Directory -Force -Path ./inputs | Out-Null
'CurrentGroupId,ProposedGroupId', "$current,$proposed" | Set-Content ./inputs/shadow-pairs.csv
pwsh -File ../validation-kit/Invoke-ValidationKit.ps1 -OutputPath ./out/vk -CheckId VK-DG-04 -InputPath ./inputs -Cloud <cloud>

# Step 5: Drill an incident
$invoke = { param($Method, $Uri, $Body, $Headers) Invoke-MgGraphRequest -Method $Method -Uri $Uri -Body $Body -Headers $Headers }
$m = New-DrPauseManifest -Invoke $invoke -Cloud <environment> -Reason 'Drill'
Invoke-DrPause -Manifest $m -Invoke $invoke            # dry run: what would pause
Invoke-DrPause -Manifest $m -Invoke $invoke -Apply
$criticalIds = @($groups | Where-Object { ($lib | Where-Object displayName -EQ $_.DisplayName).critical } | ForEach-Object Id)
Invoke-DrResume -Manifest $m -Invoke $invoke -Ids $criticalIds -Apply

# Step 5: Drill an incident
Invoke-DrResume -Manifest $m -Invoke $invoke -WaitHours 0 -Apply
$m | ConvertTo-Json -Depth 10 | Set-Content ./drill-manifest.json

# Step 6: Back it out
foreach ($g in $groups) { Remove-MgGroup -GroupId $g.Id }
Get-DrDynamicCollections -Invoke $invoke -Endpoint (Get-DrGraphEndpoint -Cloud <environment>) | Where-Object state_before -cne 'On' | Format-Table kind, displayName, state_before
```
:::

<!-- labs:end -->

- **You need:** a test tenant, never production, with fictional users whose slots match the population fixture, and a Groups Administrator for the delegated session.
- **Back it out:** step 6 deletes the test groups, then lists every dynamic group and unit that isn't on, to confirm nothing is left paused that the record didn't pause before.

## Unit 6: Knowledge check

*5 minutes*

1. Learn's resume sample runs after an incident. What happens to a group that was paused for review before the incident?
   a. It stays paused.
   b. It's turned on with the rest.
   c. The sample asks first.

2. Why does the linter work on the parsed rule, not on its text?
   a. Parsing is faster.
   b. A guard inside an `-or` protects nothing, and a text search can't tell the difference.
   c. Learn requires it.

3. You delete `-and (user.extensionAttribute11 -ne null)` from a rule. What does the pull request check show?
   a. Exit 0, because the rule still parses.
   b. Exit 2: DR-10, a failed test for `u06`, and the shadow diff `adds u06`.
   c. Exit 1, because the file changed.

4. An incident responder resumes collections from the pause manifest. Which ones can it resume?
   a. Every paused collection in the tenant.
   b. Only collections this manifest paused; it refuses any other ID.
   c. Only critical collections.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** See [what Learn's samples leave to you](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#what-they-leave-to-you).
2. **b.** See [Lint](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#lint).
3. **b.** See [the shadow diff](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#the-shadow-diff) and step 4 of the lab.
4. **b.** Critical collections can be resumed at once by ID; the rest wait. See [the pause manifest](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#the-pause-manifest).
:::

## Unit 7: Summary

*2 minutes*

You kept the rules as reviewed files with tests, linted them for the guards, saw whom a one-clause change adds, and saw why an incident pause needs a record of what was paused before.

**Evidence an ISSO keeps from this module:** the rule library and its commits, each pull request's check run and `check-results.json`; in Lab 2, the Entra audit log for the paused creation, the evaluator comparison, VK-DG-04's shadow diff and the drill manifest. Gate 4's own evidence, VK-DG-01 to 07 and the restriction decision per unit, is in the guide's [Gate 4](../../books/guides/attribute-driven-migration-implementation.md#gate-4-the-dynamic-group-library-and-administrative-units). Before shipping a rule change, work through the [Chapter 04 checklist](../../books/b19-developer-workbook/04-dynamic-rules-as-code.md#checklist).

::: {.callout-tip}
## Continue the path
[Previous: Module 2](02-a-validation-kit-check.md) · [Learning path](index.md) · [Next: Module 4, Move Group Policy as code →](04-group-policy-as-code.md)
:::
