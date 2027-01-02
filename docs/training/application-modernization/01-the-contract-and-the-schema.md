---
title: "Module 1: The contract and the schema"
description: "Workbook Chapter 01 and Book 18's target architecture: why a portfolio is modernized one application at a time, onto one architecture; an API contract the build checks against the code in both directions; errors as RFC 9457 problem details; and one Flyway file as the only source of the schema, all tested on a real PostgreSQL 18 server. About 55 minutes, with a lab on fixtures and a test-server lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 18"
series-order: 1
review-status: approved
reviewed-sha256: d0e66da5c94c47df7ed3572bd52215a00c5e2f2e09637d2aa0f6002bc66f1e83
last-reviewed: 2027-01-01
---
# Module 1: The contract and the schema {.unnumbered}

*Part of the [Application Modernization learning path](index.md). Book 18, [Chapter 01](../../books/b18-application-modernization/01-a-portfolio-not-a-rewrite.md), [Chapter 03](../../books/b18-application-modernization/03-the-target-reference-architecture.md) and [Chapter 08](../../books/b18-application-modernization/08-the-reference-implementation.md). Workbook [Chapter 01](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md). About 55 minutes.*

![The module in one picture.](../../images/diagrams/training/art/tr-am-01-opening.png){#fig-tr-am-01-opening fig-alt="The Promise and the App Must Match: Module 1. The promise is a file. It says what the app can do. Step 1, Write the promise: 'You can ask for a case' Step 2, Build the app: It does just that. Step 3, A test reads both: Are they the same? Step 4, They match: If not, it stops here. Something in the app that is not in the promise? Nobody knows it is there. So nobody checks it. The promise is the OpenAPI contract. The case request is an example."}

## Introduction (3 minutes)

A legacy application isn't rewritten all at once: Book 18 gives each application a disposition, and the ones that are refactored or rebuilt land on one target architecture, API-first, with a service that owns its data. In this module you see the reference implementation's service hold to that: a contract that can't drift from the code without a red build, errors a machine can read, and a schema that exists in exactly one file.

**The federal requirement.** The output of this module's lab is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#federal-requirements-and-evidence) table has a row for each lab step, and the kit's `config/requirements.json` holds the mapping.

| Requirement | KSI | Evidence |
|---|---|---|
| CM-3(2), Testing, Validation, and Documentation of Changes | KSI-CMT-VTD | The contract and API test reports; the evidence record |
| CM-2, Baseline Configuration | KSI-SVC-ACM | `openapi.yaml` and `V1__baseline.sql`, hashed in the record |

{{< include ../_ksi-explainer.md >}}

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain why Book 18 modernizes a portfolio one application at a time, and what *API-first* asks of a service;
- show from a test run that the service implements exactly the operations its contract documents;
- read a problem details body and say which code produced it;
- find the one file the schema lives in, and say why the migration tool doesn't keep a copy.

## Prerequisites (1 minute)

- Book 18, [Chapter 01](../../books/b18-application-modernization/01-a-portfolio-not-a-rewrite.md): ten minutes on why a portfolio, not a rewrite.
- The kit's code, unzipped as the path's [Get the code](index.md#get-the-code) says, or a clone of the repository.

## Unit 1: The target architecture (8 minutes)

Read Book 18's [Chapter 03](../../books/b18-application-modernization/03-the-target-reference-architecture.md) up to its section on front ends, then [Chapter 08's](../../books/b18-application-modernization/08-the-reference-implementation.md) *What is in it* and *The service and its contract*.

## Unit 2: The contract and the schema in code (8 minutes)

Read the workbook chapter's [What they leave to you](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#what-they-leave-to-you), [The code](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#the-code) and [Dangers](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#dangers).

## Exercise: Lab 1, fixtures, no tenant (22 minutes)

This is the workbook's [Chapter 01, Lab 1](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#lab-1-fixtures-no-tenant), split into steps. You need Java 21 and PowerShell 7.4 or later.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\app-modernization

$Run = "C:\FMWLabs\results\application-modernization-01-the-contract-and-the-schema\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: List what the contract documents
Import-Module ./powershell/AppModernization/AppModernization.psm1
Get-AmContractOperation -Path service/src/main/resources/static/openapi.yaml | Format-Table

# Step 2: Run the contract and API tests, and the lab records
./mvnw -q -pl service clean test "-Dtest=OpenApiContractTest,CaseApiTest,LabRecordsTest" "-Dlab.dir=$Run\lab"

# Step 3: Read the results
Get-AmTestResult -Path service/target/surefire-reports | Format-Table

# Step 4: See the problem details the service returned
foreach ($f in 'api-not-found', 'api-bad-number', 'api-bad-status') { $r = Read-AmJson -Path "$Run\lab\$f.json"; [pscustomobject]@{ File = $f; Status = $r.httpStatus; ContentType = $r.contentType; Title = $r.body.title; Detail = $r.body.detail } }

# Step 5: Find the schema's single source
Get-ChildItem -Recurse -Filter 'V*__*.sql' -Path service/src, migration/src | ForEach-Object { $_.FullName.Substring($PWD.Path.Length + 1) -replace '\\', '/' }

# Step 6: Write the step's evidence record
Write-AmEvidenceRecord -Step CONTRACT -Path service/src/main/resources/static/openapi.yaml, service/src/main/resources/db/migration/V1__baseline.sql, service/target/surefire-reports/TEST-gov.example.modernization.OpenApiContractTest.xml, service/target/surefire-reports/TEST-gov.example.modernization.CaseApiTest.xml -OutputPath "$Run\evidence" -AsOf 2026-11-24T00:00:00Z | Format-List Record, Step, Files, Controls, KSIs

# After the steps
Get-ChildItem C:\FMWLabs\results\application-modernization-01-the-contract-and-the-schema\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, the Maven commands included, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\app-modernization
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\application-modernization-01-the-contract-and-the-schema\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\application-modernization-01-the-contract-and-the-schema\lab1\<run>
```

The run's date is only the folder's name. The data's date is `-AsOf`, which stays the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it. Maven still writes its build and its test reports to `service/target` in the kit's folder, as every Maven build does; each run replaces them.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/app-modernization`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **List what the contract documents:**

    ```powershell
    Import-Module ./powershell/AppModernization/AppModernization.psm1
    Get-AmContractOperation -Path service/src/main/resources/static/openapi.yaml | Format-Table
    ```

    Expected output:

    ```text
    Method Path                           OperationId
    ------ ----                           -----------
    GET    /api/cases                     listCases
    GET    /api/cases/{caseNumber}        getCase
    POST   /api/cases/{caseNumber}/triage triageCase
    GET    /api/proposals                 listProposals
    POST   /api/proposals/{id}/decision   decideProposal
    ```

    Five operations, each with an `operationId`.

2. **Run the contract and API tests, and the lab records:** `clean` empties `service/target` first, so the results show only this run's tests, and `-Dlab.dir` tells the lab records where to write the API's answers: this run's folder.

    ```powershell
    ./mvnw -q -pl service clean test "-Dtest=OpenApiContractTest,CaseApiTest,LabRecordsTest" "-Dlab.dir=$Run\lab"
    ```

    Expected output, once Maven has its dependencies (the first run also downloads Maven, the PostgreSQL binaries and the test libraries, and prints their progress):

    ```text
    OpenJDK 64-Bit Server VM warning: Sharing is only supported for boot loader classes because bootstrap classpath has been appended
    ```

    Quiet means passed: Maven prints nothing unless a test fails. The one line the JVM prints, a warning that class sharing is limited because the test agent extends the class path, is harmless. The run takes a few minutes: the tests start a real PostgreSQL 18 server. The tests' own log is in `service/target/surefire-reports`.

3. **Read the results:**

    ```powershell
    Get-AmTestResult -Path service/target/surefire-reports | Format-Table
    ```

    Expected output:

    ```text
    Class               Tests Failures Errors Skipped
    -----               ----- -------- ------ -------
    LabRecordsTest          3        0      0       0
    CaseApiTest             8        0      0       0
    OpenApiContractTest     2        0      0       0
    ```

    No failures or errors in `OpenApiContractTest`, `CaseApiTest` or `LabRecordsTest`.

4. **See the problem details the service returned:**

    ```powershell
    foreach ($f in 'api-not-found', 'api-bad-number', 'api-bad-status') { $r = Read-AmJson -Path "$Run\lab\$f.json"; [pscustomobject]@{ File = $f; Status = $r.httpStatus; ContentType = $r.contentType; Title = $r.body.title; Detail = $r.body.detail } }
    ```

    Expected output:

    ```text
    File        : api-not-found
    Status      : 404
    ContentType : application/problem+json
    Title       : Not found
    Detail      : Case C-999999 not found

    File        : api-bad-number
    Status      : 400
    ContentType : application/problem+json
    Title       : Invalid request
    Detail      : Case number must match ^C-[0-9]{6}$

    File        : api-bad-status
    Status      : 400
    ContentType : application/problem+json
    Title       : Bad Request
    Detail      : Failed to convert 'status' with value: 'LOST'
    ```

    Every one is `application/problem+json`. The first two come from the kit's handler; the third, a value Spring can't convert to the `status` enumeration, from Spring's own.

5. **Find the schema's single source:**

    ```powershell
    Get-ChildItem -Recurse -Filter 'V*__*.sql' -Path service/src, migration/src | ForEach-Object { $_.FullName.Substring($PWD.Path.Length + 1) -replace '\\', '/' }
    ```

    Expected output:

    ```text
    service/src/main/resources/db/migration/V1__baseline.sql
    service/src/main/resources/db/sample/V100__sample_data.sql
    ```

    Two files: the baseline, and the demo data the `demo` profile adds. The migration tool has no copy.

6. **Write the step's evidence record:**

    ```powershell
    Write-AmEvidenceRecord -Step CONTRACT -Path service/src/main/resources/static/openapi.yaml, service/src/main/resources/db/migration/V1__baseline.sql, service/target/surefire-reports/TEST-gov.example.modernization.OpenApiContractTest.xml, service/target/surefire-reports/TEST-gov.example.modernization.CaseApiTest.xml -OutputPath "$Run\evidence" -AsOf 2026-11-24T00:00:00Z | Format-List Record, Step, Files, Controls, KSIs
    ```

    Expected output:

    ```text
    Record   : record-001-CONTRACT.json
    Step     : CONTRACT
    Files    : 4
    Controls : CM-2 CM-3(2)
    KSIs     : KSI-SVC-ACM KSI-CMT-VTD
    ```

    The record is in `$Run\evidence`, with each file's SHA-256.

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: this run's results stay in `$Run`, and the kit's folder holds only Maven's `service/target`, which the next run replaces. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\application-modernization-01-the-contract-and-the-schema\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, a test PostgreSQL server (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 01, Lab 2](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#lab-2-a-test-postgresql-server). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 01, Lab 2](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#lab-2-a-test-postgresql-server), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Point the service at the test database
$env:DB_URL = 'jdbc:postgresql://<pg-host>:5432/<database>'
$env:DB_USER = '<db-user>'
$env:DB_PASSWORD = Read-Host 'Database password' -MaskInput

# Step 2: Build it and start it with the demo data
./mvnw -q -pl service package -DskipTests
$svc = Start-Process java -ArgumentList '-jar', 'service/target/case-service-0.1.0-SNAPSHOT.jar', '--spring.profiles.active=demo' -PassThru -NoNewWindow -RedirectStandardOutput service-test.log
do { Start-Sleep -Seconds 2 } until ((Invoke-RestMethod http://localhost:8080/actuator/health -ErrorAction SilentlyContinue).status -eq 'UP')

# Step 3: Call it as the contract says
Invoke-RestMethod 'http://localhost:8080/api/cases?status=OPEN' | Format-Table caseNumber, status, openedOn, amountClaimed
Invoke-WebRequest http://localhost:8080/api/cases/C-999999 -SkipHttpErrorCheck | Select-Object StatusCode, @{ n = 'ContentType'; e = { $_.Headers['Content-Type'] } }, Content
(Invoke-WebRequest http://localhost:8080/openapi.yaml).Content.Split("`n")[0..3]

# Step 4: Check Flyway applied one migration, and the demo data
psql -h <pg-host> -U <db-user> -d <database> -c 'select version, description, success from flyway_schema_history order by installed_rank'

# Step 5: Back it out
Stop-Process -Id $svc.Id
psql -h <pg-host> -U <db-user> -d postgres -c 'DROP DATABASE <database>'
Remove-Item service-test.log; Remove-Item Env:DB_URL, Env:DB_USER, Env:DB_PASSWORD
```
:::

<!-- labs:end -->

- **You need:** a PostgreSQL 16 or later test server with an empty database you may drop, `psql`, and Java 21; never production.
- **What you do:** point the service at the database, start it with the demo data, call each operation as the contract says, and read Flyway's history table.
- **Back-out:** stop the service, drop the test database and clear the session's environment variables.

## Knowledge check (5 minutes)

1. A developer adds `GET /api/cases/{caseNumber}/history` to a controller but not to `openapi.yaml`. What happens?
    a. Nothing until a client calls it
    b. The contract test fails the build
    c. Spring adds it to the contract
    d. The gateway refuses it at runtime
2. Which media type does every error the service raises carry?
    a. `text/html`
    b. `application/json`
    c. `application/problem+json`
    d. `text/plain`
3. Why does the migration tool's test apply the service's Flyway folder instead of its own copy of the schema?
    a. It's faster
    b. Two copies of a schema drift apart, so the target exists in one file
    c. Flyway can't read a second folder
    d. H2 needs it
4. Why do the service tests run on PostgreSQL 18 rather than an in-memory database?
    a. An in-memory stand-in hides the real engine's behavior
    b. PostgreSQL is faster
    c. Spring Boot requires it
    d. The contract test needs SQL

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [What they leave to you](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#what-they-leave-to-you).
2. **c.** Taught in Lab 1, step 4, and [Verified facts](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#verified-facts).
3. **b.** Taught in [What they leave to you](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#what-they-leave-to-you).
4. **a.** Taught in [What they leave to you](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#what-they-leave-to-you).
:::

## Summary (2 minutes)

You listed the contract's five operations, ran the contract and API tests on PostgreSQL 18, read three problem details bodies, found the schema's one file, and wrote the step's evidence record.

**The evidence an ISSO keeps** from this module: the contract and API test reports from the pipeline, `openapi.yaml` and `V1__baseline.sql` at the release's commit, and the `CONTRACT` evidence record. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/application-modernization/01-the-contract-and-the-schema-the-service-owns.md#checklist).

**Next:** [Module 2: Moving the data](02-moving-the-data.md).
