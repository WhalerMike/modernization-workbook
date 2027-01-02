---
title: "Ticket-to-Machine, Module 1: The Loop and the Typed Task"
subtitle: "Where the kit sits in Book 13's five-step loop, and how to check the identity finding before it reaches ServiceNow"
description: "Module 1 of the Ticket-to-Machine learning path. You map the kit's files to the loop's five steps, learn the identity finding's data contract, and validate payloads on a laptop with finding_contract.py. Guide Gate 4; workbook Chapter 01."
research-status: draft
research-type: training module
research-book: "Books 13, 15"
series-order: 1
date-modified: 2026-11-01
review-status: approved
reviewed-sha256: a505c4df7b2396de98559fb5c51f2d712df4e12cedf8ea4e91a936ec46fd8852
last-reviewed: 2027-01-01
---
# Ticket-to-Machine, Module 1: The Loop and the Typed Task {.unnumbered}

**Learning path:** [Ticket-to-Machine on ServiceNow and SailPoint](index.md) · Module 1 of 7 · 50 minutes · Guide [Gate 4](../../books/guides/ttm-servicenow-sailpoint.md#step-4-open-the-front-door) · Workbook [Chapter 01](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md)

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_TTM_Module_1.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_TTM_Module_1_Narrated) (about 14 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_TTM_Module_1_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-ttm-module-1/Training_TTM_Module_1_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-ttm-module-1/Training_TTM_Module_1_Narrated.vtt).

![The module in one picture.](../../images/diagrams/training/art/tr-ttm-01-opening.png){#fig-tr-ttm-01-opening fig-alt="Five Steps, Around and Around: Module 1. The whole idea on one page. Step 1, Test: Look at the systems. Step 2, Find what is off: It does not match the record. Step 3, Open a task: With an owner and a clock. Step 4, Fix it: A machine, if it can. Step 5, Look again: Then close, with proof. A task must say what 'right' looks like: If it does not, nobody can check it."}

## Unit 1: Introduction

*3 minutes, with the objectives and prerequisites*

Your agency's service desk closes an access ticket when a technician types "done." Nobody can say who owned the drift, when it fell due, or what the account should look like afterward. Book 13's answer is a typed task: one record with a class, a severity, an owner, a clock and an intended state that a later re-read can check. Every step of the loop writes or reads that record, so you start with it.

**The federal requirement.** Gate 4 turns findings and requests into documented, owned, clocked records. The guide's [Gate 4 requirements and evidence table](../../books/guides/ttm-servicenow-sailpoint.md#step-4-open-the-front-door) maps it to NIST SP 800-53 CM-3, RA-7, CA-7 and AC-5, and the chapter's [federal requirements and evidence](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#federal-requirements-and-evidence) says what the contract check proves and who keeps it. Each table's KSI column names the FedRAMP 20x Key Security Indicators to line your evidence up with; your cloud providers report against them, the agency doesn't.

### Learning objectives

In this module, you'll:

- Explain the loop's five steps and name the kit file for each step that has one, and the step that has none.
- Describe the fields of the identity finding's data contract and what each one is for.
- Validate a finding payload on a laptop and predict whether ServiceNow accepts, rejects or de-duplicates it, and when it falls due.
- Recognize an intended state that gives the re-read nothing to check.

### Prerequisites

- The path's [prerequisites](index.md#prerequisites), and the [Lab 1 tools](index.md#what-you-need-for-the-labs).
- No ServiceNow instance or SailPoint tenant until Lab 2.

## Unit 2: The loop, and where the kit sits

*8 minutes*

The loop has five steps: test, detect drift, raise a typed task, actuate on the native surface, and close with evidence. The kit has three builds in Pass 1 that cover four of them and leaves actuation to a later pass. Read these, in order:

1. [Book 13, Appendix B: the coordination loop](../../books/b13-governance/appendix-b-ticket-to-machine-reference.md#the-coordination-loop), for the five steps.
2. [Chapter 01: the loop, and where the kit sits](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#the-loop-and-where-the-kit-sits), for the table that maps each step to a kit file and a chapter.
3. [The guide's loop at a glance](../../books/guides/ttm-servicenow-sailpoint.md#the-loop-at-a-glance), for the products that do each step, and the four gaps between the products and the loop.

As you read, note which step has no code in Pass 1. You'll meet it again in Module 6.

![The loop on ServiceNow and SailPoint, from the guide: SailPoint governs and provisions, ServiceNow is the front door and the record, and a re-read, not the ticket status, closes the task.](../../images/diagrams/guides/art/ttm-snow-who-does-what.png){#fig-ttm-snow-sailpoint fig-alt="Who Does What? One loop, from HR and back. Step 1, HR: Has the true facts. Step 2, SailPoint: Compares, and makes the change. Step 3, Entra ID and AD: The account changes. Step 4, Look again: Is it right now? Step 5, ServiceNow: Closes the record. Requests start in ServiceNow too: It asks for a yes, then hands the work to SailPoint. No connection to an app? A person does it by hand, writes it down, and it has an end date. ServiceNow also has its own connection to Entra for simple, low-risk tasks."}

## Unit 3: The identity finding and its contract

*10 minutes*

The Scripted REST resource inside ServiceNow enforces the finding's contract: it validates the payload, maps severity to a priority and a due date on the program's tempo, de-duplicates against an active finding, and derives an intended state when the payload has none. Until Chapter 01, nothing outside ServiceNow applied the same rules, so a client learned a payload was wrong only from a 400 on a live instance.

`finding_contract.py` applies those rules on a laptop, and a test keeps its constants in step with the script. Read:

- [Chapter 01: what exists](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#what-exists) and [what this chapter adds](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#what-this-chapter-adds), especially `is_checkable`.
- The contract's fields in the [kit's README](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/servicenow-sailpoint/README.md#the-identity-finding-data-contract), and where they land in Book 13's evidence record in the [implementation example's table](../../books/guides/snow-sailpoint-integration-kit.md#the-identity-finding-and-book-13s-evidence-record).
- [Book 13, Appendix B: severity and tempo](../../books/b13-governance/appendix-b-ticket-to-machine-reference.md#severity-and-tempo), for the windows the due dates come from.

## Unit 4: Exercise: Lab 1 (fixtures, no tenant)

*22 minutes*

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\ticket-to-machine-code\servicenow-sailpoint

$Run = "C:\FMWLabs\results\ticket-to-machine-01-the-loop-and-the-typed-task\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1
python -m pytest -q -p no:cacheprovider tests/python/test_finding_contract.py

# Step 2
python clients/python/finding_contract.py --validate tests/fixtures/payloads/samples.json --now 2026-11-01T12:00:00Z

# Step 3
node --test tests/servicenow/servicenow_scripts.test.js

# Step 4
python clients/python/identity_drift.py --hr-csv tests/fixtures/hr_extract.csv --config tests/fixtures/config.fixtures.json --graph-users-json tests/fixtures/graph_users.json --isc-identities-json tests/fixtures/isc_identities.json --isc-accounts-json tests/fixtures/isc_uncorrelated_accounts.json --entra-audit-json tests/fixtures/entra_audit.json --out-json "$Run\day1.json" --out-csv "$Run\day1.csv"
python clients/python/finding_contract.py --from-drift "$Run\day1.json" --now 2026-11-01T12:00:00Z

# Step 5: List your runs
Get-ChildItem C:\FMWLabs\results\ticket-to-machine-01-the-loop-and-the-typed-task\lab1 -Name
```

:::

<!-- labs:end -->

You check payloads the way the Scripted REST resource would, then check every payload the drift client would post. The chapter's [Lab 1](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#lab-1-fixtures-no-tenant) explains each result.

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, the Python and Node.js commands included, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\ticket-to-machine-code\servicenow-sailpoint
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\ticket-to-machine-01-the-loop-and-the-typed-task\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\ticket-to-machine-01-the-loop-and-the-typed-task\lab1\<run>
```

The run's date is only the folder's name. The data's date is `--now`, which stays the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/ticket-to-machine-code/servicenow-sailpoint`, make the run folder with `Run=/c/FMWLabs/results/ticket-to-machine-01-the-loop-and-the-typed-task/lab1/$(date -u +%Y-%m-%dT%H%M%SZ); mkdir -p "$Run"`, and Steps 1 to 4 run the same there, with `"$Run/day1.json"` in place of `"$Run\day1.json"`; list the runs with `ls`. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. Run the chapter's tests.

   ```powershell
   python -m pytest -q -p no:cacheprovider tests/python/test_finding_contract.py
   ```

   Expected: a line of 26 dots, then `26 passed in` and the time the run took, which differs from run to run.

2. Check five sample payloads.

   ```powershell
   python clients/python/finding_contract.py --validate tests/fixtures/payloads/samples.json --now 2026-11-01T12:00:00Z
   ```

   Expected output (the command exits 1, because two payloads would be rejected):

   ```text
   sample-1-good: ok stale_access P2 priority 2 due 2026-11-01T13:00:00Z system entra_user
   sample-2-typo: 400 drift_class must be one of missing_identity, stale_access, orphan_account, attribute_drift, unauthorized_write, credential_drift, schema_drift
   sample-3-empty-intent: ok unauthorized_write P2 priority 2 due 2026-11-01T13:00:00Z system isc_account
   sample-3-empty-intent: warning: intended_state names nothing a re-read can check (expected: Book 13 routes this class to a person, who sets it)
   sample-4-bad-severity: 400 severity must be P1, P2, P3 or P4
   sample-5-closure: ok closure_signal (moves matches to Awaiting verification; never closes)
   3 accepted, 2 rejected, 0 would de-duplicate
   ```

3. Run the ServiceNow script's own tests, the rules the Python mirrors.

   ```powershell
   node --test tests/servicenow/servicenow_scripts.test.js
   ```

   Expected: fifteen lines that start with `✔`, one per test, each ending with its run time; then these lines:

   ```text
   ℹ tests 15
   ℹ suites 0
   ℹ pass 15
   ℹ fail 0
   ℹ cancelled 0
   ℹ skipped 0
   ℹ todo 0
   ```

   and a last line, `ℹ duration_ms`, with the run's time.

4. Run the drift reconciliation over the fixtures, then check the payloads it would post.

   ```powershell
   python clients/python/identity_drift.py --hr-csv tests/fixtures/hr_extract.csv --config tests/fixtures/config.fixtures.json --graph-users-json tests/fixtures/graph_users.json --isc-identities-json tests/fixtures/isc_identities.json --isc-accounts-json tests/fixtures/isc_uncorrelated_accounts.json --entra-audit-json tests/fixtures/entra_audit.json --out-json "$Run\day1.json" --out-csv "$Run\day1.csv"
   python clients/python/finding_contract.py --from-drift "$Run\day1.json" --now 2026-11-01T12:00:00Z
   ```

   Expected output, the drift run's summary and then one line per payload:

   ```text
   {
     "counts": {
       "attribute_drift": 4,
       "missing_identity": 2,
       "orphan_account": 3,
       "stale_access": 2,
       "unauthorized_write": 1
     },
     "not_computed": {
       "credential_drift": "needs the card management system and Intune certificate reports",
       "schema_drift": "needs the provisioning middleware's validation output"
     },
     "out_json": "C:\\FMWLabs\\results\\ticket-to-machine-01-the-loop-and-the-typed-task\\lab1\\<run>\\day1.json",
     "out_csv": "C:\\FMWLabs\\results\\ticket-to-machine-01-the-loop-and-the-typed-task\\lab1\\<run>\\day1.csv"
   }
   1f0e34ebf049f163: ok attribute_drift P3 priority 3 due 2026-11-02T12:00:00Z system entra_user
   72cff206ce2db7b6: ok attribute_drift P3 priority 3 due 2026-11-02T12:00:00Z system entra_user
   0c7a86509768048c: ok attribute_drift P3 priority 3 due 2026-11-02T12:00:00Z system isc_account
   40961ae8da0e8cf3: ok attribute_drift P3 priority 3 due 2026-11-02T12:00:00Z system isc_account
   08c2e4690b59573a: ok missing_identity P2 priority 2 due 2026-11-01T13:00:00Z system entra_user
   08c2e4690b59573a: warning: intended_state names nothing a re-read can check (expected: Book 13 routes this class to a person, who sets it)
   c1b977b25ed6f817: ok missing_identity P2 priority 2 due 2026-11-01T13:00:00Z system isc_account
   c1b977b25ed6f817: warning: intended_state names nothing a re-read can check (expected: Book 13 routes this class to a person, who sets it)
   b7bdb5b9de78f5f3: ok orphan_account P2 priority 2 due 2026-11-01T13:00:00Z system entra_user
   2a17e849e5a24201: ok orphan_account P2 priority 2 due 2026-11-01T13:00:00Z system entra_user
   c72aab571b3a9237: ok orphan_account P2 priority 2 due 2026-11-01T13:00:00Z system isc_account
   c687d8f1a72b2a3f: ok stale_access P2 priority 2 due 2026-11-01T13:00:00Z system entra_user
   7590182ce4647db8: ok stale_access P2 priority 2 due 2026-11-01T13:00:00Z system isc_account
   7aabec019d85a331: ok unauthorized_write P2 priority 2 due 2026-11-01T13:00:00Z system entra_user
   7aabec019d85a331: warning: intended_state names nothing a re-read can check (expected: Book 13 routes this class to a person, who sets it)
   12 accepted, 0 rejected, 0 would de-duplicate
   ```

   Twelve lines say `ok`, and three carry the warning: the two missing identities and the unauthorized write.

5. **List your runs.**

   <!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

   Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

   ```powershell
   Get-ChildItem C:\FMWLabs\results\ticket-to-machine-01-the-loop-and-the-typed-task\lab1 -Name
   ```

   Expected output: one line per run, oldest first, the last one this run:

   ```text
   <run>
   ```

   <!-- lab-setup:end -->

**Check your work:** for any payload, you can say what the Scripted REST resource will do with it.

## Unit 5: Exercise: Lab 2 (your test instance)

*Not timed. Not run by the authors.*

In a ServiceNow Personal Developer Instance, never production, you build the finding table and the Scripted REST resource, lock it down with a `REST_Endpoint` ACL, post a payload you checked in Lab 1, and confirm the de-duplication and the 400. Follow [Chapter 01, Lab 2](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#lab-2-a-servicenow-developer-instance).

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 01, Lab 2](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#lab-2-a-servicenow-developer-instance), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```bash
# Step 1: Build the table and the resource
mkdir -p out
python - servicenow/scripted-rest-identity-finding.js out/lab2-01-build.js <<'EOF'
import json, sys
fields = [("u_source", "Source", "string", 40), ("u_drift_class", "Drift class", "string", 40),
          ("u_severity", "Severity", "string", 40), ("u_system", "System", "string", 40),
          ("u_subject_id", "Subject ID", "string", 100), ("u_account_id", "Account ID", "string", 100),
          ("u_identity_id", "Identity ID", "string", 100), ("u_employee_id", "Employee ID", "string", 100),
          ("u_native_identity", "Native identity", "string", 512), ("u_source_id", "Source ID", "string", 100),
          ("u_source_name", "Source name", "string", 100), ("u_attribute", "Attribute", "string", 255),
          ("u_expected_value", "Expected value", "string", 4000), ("u_observed_value", "Observed value", "string", 4000),
          ("u_intended_state", "Intended state", "string", 4000), ("u_origin", "Origin", "string", 4000),
          ("u_dedupe_key", "Dedupe key", "string", 512), ("u_occurrences", "Occurrences", "integer", 40),
          ("u_detected_at", "Detected at", "glide_date_time", 40), ("u_last_seen", "Last seen", "glide_date_time", 40),
          ("u_awaiting_since", "Awaiting since", "glide_date_time", 40), ("u_evidence", "Evidence", "string", 4000),
          ("u_evidence_hash", "Evidence hash", "string", 64), ("u_verified_at", "Verified at", "glide_date_time", 40),
          ("u_raw_event", "Raw event", "string", 4000)]
choices = {"u_drift_class": ["missing_identity", "stale_access", "orphan_account", "attribute_drift",
                             "unauthorized_write", "credential_drift", "schema_drift"],
           "u_severity": ["P1", "P2", "P3", "P4"], "u_system": ["isc_account", "isc_identity", "entra_user"]}
template = """// Ticket-to-Machine Lab 2, Chapter 01, step 1. Scripts - Background, scope x_example_idkit, Record for rollback checked.
var RESOURCE_SCRIPT = __RESOURCE__;
var FIELDS = __FIELDS__;
var CHOICES = __CHOICES__;
function find(table, query) {
  var gr = new GlideRecord(table);
  for (var k in query) { gr.addQuery(k, query[k]); }
  gr.setLimit(1);
  gr.query();
  return gr.next() ? gr : null;
}
function ensure(table, query, values) {
  var found = find(table, query);
  if (found) { gs.info('exists  ' + table + ' ' + JSON.stringify(query)); return found.getUniqueValue(); }
  var gr = new GlideRecord(table);
  gr.initialize();
  var k;
  for (k in query) { gr.setValue(k, query[k]); }
  for (k in values) { gr.setValue(k, values[k]); }
  var id = gr.insert();
  gs.info((id ? 'created ' : 'FAILED  ') + table + ' ' + JSON.stringify(query));
  return id;
}
ensure('sys_db_object', {name: 'u_identity_finding'}, {label: 'Identity Finding', super_class: find('sys_db_object', {name: 'task'}).getUniqueValue()});
for (var i = 0; i < FIELDS.length; i++) {
  var f = FIELDS[i];
  ensure('sys_dictionary', {name: 'u_identity_finding', element: f[0]},
         {column_label: f[1], internal_type: f[2], max_length: String(f[3]), choice: CHOICES[f[0]] ? '1' : '0'});
}
for (var element in CHOICES) {
  for (var j = 0; j < CHOICES[element].length; j++) {
    ensure('sys_choice', {name: 'u_identity_finding', element: element, value: CHOICES[element][j]},
           {label: CHOICES[element][j], sequence: String(j + 1), language: 'en'});
  }
}
var states = new GlideRecord('sys_choice');
states.addQuery('name', 'task');
states.addQuery('element', 'state');
states.addQuery('language', 'en');
states.query();
while (states.next()) {
  ensure('sys_choice', {name: 'u_identity_finding', element: 'state', value: states.getValue('value')},
         {label: states.getValue('label'), sequence: states.getValue('sequence'), language: 'en'});
}
ensure('sys_choice', {name: 'u_identity_finding', element: 'state', value: '18'},
       {label: 'Awaiting verification', sequence: '18', language: 'en'});
var api = ensure('sys_ws_definition', {service_id: 'identity_findings'}, {name: 'identity_findings', active: 'true'});
ensure('sys_ws_operation', {web_service_definition: api, name: 'finding'},
       {http_method: 'POST', relative_path: '/finding', operation_script: RESOURCE_SCRIPT,
        requires_authentication: 'true', active: 'true'});
gs.info('API base path: ' + find('sys_ws_definition', {service_id: 'identity_findings'}).getValue('base_uri'));
"""
script = (template.replace("__RESOURCE__", json.dumps(open(sys.argv[1], encoding="utf-8").read()))
          .replace("__FIELDS__", json.dumps(fields)).replace("__CHOICES__", json.dumps(choices)))
open(sys.argv[2], "w", encoding="utf-8").write(script)
print("wrote", sys.argv[2])
EOF

# Step 1: Build the table and the resource
curl -s -u "<admin-user>:<admin-password>" -H "Accept: application/json" "https://<instance>.service-now.com/api/now/table/sys_dictionary?sysparm_query=name=u_identity_finding^elementSTARTSWITHu_&sysparm_fields=element,internal_type,max_length&sysparm_limit=100"
curl -s -u "<admin-user>:<admin-password>" -H "Accept: application/json" "https://<instance>.service-now.com/api/now/table/sys_ws_operation?sysparm_query=web_service_definition.service_id=identity_findings&sysparm_fields=name,http_method,relative_path,requires_authentication"

# Step 2: Lock the resource down
export SN_ADMIN="<admin-user>:<admin-password>"
export SN_TABLE="https://<instance>.service-now.com/api/now/table"
WRITER_ID=$(curl -s -u "$SN_ADMIN" -H "Content-Type: application/json" -H "Accept: application/json" -X POST --data '{"user_name": "<writer-user>", "first_name": "Lab", "last_name": "Finding writer", "web_service_access_only": "true"}' "$SN_TABLE/sys_user" | python -c "import json,sys; print(json.load(sys.stdin)['result']['sys_id'])")
curl -s -o /dev/null -w "password: HTTP %{http_code}\n" -u "$SN_ADMIN" -H "Content-Type: application/json" -H "Accept: application/json" -X PATCH --data '{"user_password": "<writer-password>"}' "$SN_TABLE/sys_user/$WRITER_ID?sysparm_input_display_value=true"
ROLE_ID=$(curl -s -u "$SN_ADMIN" -H "Accept: application/json" "$SN_TABLE/sys_user_role?sysparm_query=name=x_example_idkit.finding_writer&sysparm_fields=sys_id" | python -c "import json,sys; print(json.load(sys.stdin)['result'][0]['sys_id'])")
curl -s -o /dev/null -w "role: HTTP %{http_code}\n" -u "$SN_ADMIN" -H "Content-Type: application/json" -H "Accept: application/json" -X POST --data "{\"user\": \"$WRITER_ID\", \"role\": \"$ROLE_ID\"}" "$SN_TABLE/sys_user_has_role"

# Step 3: Check a payload first, then post it
python clients/python/finding_contract.py --validate tests/fixtures/payloads/valid_finding.json
curl -s -w "\nHTTP %{http_code}\n" -u "<writer-user>:<writer-password>" -H "Content-Type: application/json" -H "Accept: application/json" -X POST --data @tests/fixtures/payloads/valid_finding.json "https://<instance>.service-now.com/api/x_example_idkit/identity_findings/finding"

# Step 3: Check a payload first, then post it
curl -s -w "\nHTTP %{http_code}\n" -u "<writer-user>:<writer-password>" -H "Content-Type: application/json" -H "Accept: application/json" -X POST --data @tests/fixtures/payloads/valid_finding.json "https://<instance>.service-now.com/api/x_example_idkit/identity_findings/finding"

# Step 4: Post samples.json's second payload
python -c "import json; print(json.dumps(json.load(open('tests/fixtures/payloads/samples.json'))[1]))" | curl -s -w "\nHTTP %{http_code}\n" -u "<writer-user>:<writer-password>" -H "Content-Type: application/json" -H "Accept: application/json" -X POST --data @- "https://<instance>.service-now.com/api/x_example_idkit/identity_findings/finding"

# Step 5: Back it out
export SN_ADMIN="<admin-user>:<admin-password>"
export SN_TABLE="https://<instance>.service-now.com/api/now/table"
curl -s -u "$SN_ADMIN" -H "Accept: application/json" "$SN_TABLE/u_identity_finding?sysparm_fields=sys_id&sysparm_limit=1000" | python -c "import json,sys; print('\n'.join(r['sys_id'] for r in json.load(sys.stdin)['result']))" | while read -r id; do curl -s -o /dev/null -w "finding $id: HTTP %{http_code}\n" -u "$SN_ADMIN" -X DELETE "$SN_TABLE/u_identity_finding/$id"; done
curl -s -u "$SN_ADMIN" -H "Accept: application/json" "$SN_TABLE/sys_user_has_role?sysparm_query=user.user_name=<writer-user>&sysparm_fields=sys_id" | python -c "import json,sys; print('\n'.join(r['sys_id'] for r in json.load(sys.stdin)['result']))" | while read -r id; do curl -s -o /dev/null -w "role grant $id: HTTP %{http_code}\n" -u "$SN_ADMIN" -X DELETE "$SN_TABLE/sys_user_has_role/$id"; done
curl -s -u "$SN_ADMIN" -H "Accept: application/json" "$SN_TABLE/sys_user?sysparm_query=user_name=<writer-user>&sysparm_fields=sys_id" | python -c "import json,sys; print('\n'.join(r['sys_id'] for r in json.load(sys.stdin)['result']))" | while read -r id; do curl -s -o /dev/null -w "user $id: HTTP %{http_code}\n" -u "$SN_ADMIN" -X DELETE "$SN_TABLE/sys_user/$id"; done
unset SN_ADMIN SN_TABLE WRITER_ID ROLE_ID

# Step 5: Back it out
curl -s -o /dev/null -w "u_identity_finding: HTTP %{http_code}\n" -u "<admin-user>:<admin-password>" -H "Accept: application/json" "https://<instance>.service-now.com/api/now/table/u_identity_finding?sysparm_limit=1"
```
:::

<!-- labs:end -->

- **You need:** a Personal Developer Instance, and the `web_service_admin` role to create the Scripted REST API.
- **Back it out:** step 5 of the chapter's Lab 2 deletes the test records, the ACL, the role, the API and the scoped application.

## Unit 6: Knowledge check

*5 minutes*

1. A payload has `drift_class` set to `stale_access` and no `severity`. What does the Scripted REST resource do?
   a. Rejects it with a 400, because severity is required.
   b. Accepts it as P4, with a 72-hour window.
   c. Accepts it with the class default, P2, and a one-hour window.

2. An intended state is `{"attributes": {}, "entitlements_absent": []}`. Why does `finding_contract.py` warn about it?
   a. ServiceNow rejects an empty object with a 400.
   b. It looks present, but a re-read finds no difference against it and would close the record on nothing.
   c. It makes the finding de-duplicate against every other finding for the subject.

3. What does a `closure_signal` payload do to matching findings?
   a. Closes them.
   b. Moves them to *Awaiting verification*; it never closes them.
   c. Reopens them for the owner to review.

4. Which loop step has no code in the kit's Pass 1?
   a. Raise a typed task.
   b. Actuate on the native surface.
   c. Close with evidence.

::: {.callout-tip collapse="true"}
## Check your answers
1. **c.** The script defaults severity by class, and sample 1 got P2 with a one-hour window. See [Chapter 01, Lab 1](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#lab-1-fixtures-no-tenant).
2. **b.** A non-empty object can still name nothing checkable. See `is_checkable` in [what this chapter adds](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#what-this-chapter-adds).
3. **b.** A signal moves matches to *Awaiting verification*; only a re-read closes. See sample 5 in [Chapter 01, Lab 1](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#lab-1-fixtures-no-tenant).
4. **b.** No Pass 1 code writes to Entra ID, Active Directory or ISC. See [the loop, and where the kit sits](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#the-loop-and-where-the-kit-sits).
:::

## Unit 7: Summary

*2 minutes*

You mapped the kit to the loop, read the finding's contract, and checked payloads on a laptop the way ServiceNow will, including every payload the drift client would post.

**Evidence an ISSO keeps from this module:** the ServiceNow finding records and the contract tests in the repository; each record's due date, which Module 7 measures. The chapter's [federal requirements and evidence](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#federal-requirements-and-evidence) lists them; before shipping, work through its [checklist](../../project-plans/developer-workbooks/ticket-to-machine/01-the-loop-and-the-typed-task.md#checklist).

::: {.callout-tip}
## Continue the path
[Learning path](index.md) · [Next: Module 2, The boundary and least privilege →](02-boundary-and-least-privilege.md)
:::
