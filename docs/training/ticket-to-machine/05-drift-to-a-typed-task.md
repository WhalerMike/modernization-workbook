---
title: "Ticket-to-Machine, Module 5: Drift to a Typed Task"
subtitle: "See the exact finding an ISC event produces, and test a workflow change before you import it"
description: "Module 5 of the Ticket-to-Machine learning path. You learn how the three ISC workflows turn events into findings or closure signals, resolve each workflow's body against a saved trigger input with workflow_payload.py, and see the two fixes the tool found: multivalued changes reverted and the attribute in the de-duplication key. Guide Gates 3 and 4; workbook Chapter 04."
research-status: draft
research-type: training module
research-book: "Books 13, 15"
series-order: 5
date-modified: 2026-11-01
review-status: approved
reviewed-sha256: a8742bacce0fa269604b8f57d7e32cc1341a3748e967155b5f0918310205afcc
last-reviewed: 2027-01-01
---
# Ticket-to-Machine, Module 5: Drift to a Typed Task {.unnumbered}

**Learning path:** [Ticket-to-Machine on ServiceNow and SailPoint](index.md) · Module 5 of 7 · 45 minutes · Guide [Gate 3](../../books/guides/ttm-servicenow-sailpoint.md#step-3-connect-the-sources-and-measure-the-starting-drift) and [Gate 4](../../books/guides/ttm-servicenow-sailpoint.md#step-4-open-the-front-door) · Workbook [Chapter 04](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md)

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_TTM_Module_5.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_TTM_Module_5_Narrated) (about 14 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_TTM_Module_5_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-ttm-module-5/Training_TTM_Module_5_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-ttm-module-5/Training_TTM_Module_5_Narrated.vtt).

![The module in one picture.](../../images/diagrams/training/art/tr-ttm-05-opening.png){#fig-tr-ttm-05-opening fig-alt="From 'Something Changed' to a Task: Module 5. Three kinds of signals. Someone changed it by hand: Open a task. We will put it back. A fact about a person changed: Open a task. We keep the new fact. The work was done: Do not close yet. It only means: go and look. Try it on your laptop first: See what the task will look like before you turn it on."}

## Unit 1: Introduction

*3 minutes, with the objectives and prerequisites*

Someone adds a proxy address to an Active Directory account outside the governed process. SailPoint's Native Change Detection sees it, a workflow posts it to ServiceNow, and a finding opens. But if the workflow doesn't send that kind of change, the finding's intended state is empty, and the re-read in Module 6 has nothing to disagree with. In this module you see the exact payload each workflow produces, on a laptop, before any workflow runs in a tenant.

**The federal requirement.** The guide's [Gate 3](../../books/guides/ttm-servicenow-sailpoint.md#step-3-connect-the-sources-and-measure-the-starting-drift) and [Gate 4](../../books/guides/ttm-servicenow-sailpoint.md#step-4-open-the-front-door) requirements tables cover detection and the front door. [Chapter 04's table](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#federal-requirements-and-evidence) maps an out-of-process write raised as an owned, clocked finding to NIST SP 800-53 CM-3 and SI-4, and a tested workflow change to CM-3 and SA-11. Each table's KSI column names the FedRAMP 20x Key Security Indicators to line your evidence up with; your cloud providers report against them, the agency doesn't.

### Learning objectives

In this module, you'll:

- Describe the three ISC workflows and what each event becomes in ServiceNow.
- Resolve a workflow's body against a saved trigger input and read the payload, the intended state and the de-duplication key.
- Explain the two gaps the tool found, and how each was fixed.
- Verify that a closure signal never closes a finding.

### Prerequisites

- [Module 4](04-sources-and-starting-drift.md), and Module 1's [contract](01-the-loop-and-the-typed-task.md#unit-3-the-identity-finding-and-its-contract).

## Unit 2: Three workflows, one front door

*8 minutes*

The kit has one ISC workflow per trigger: a native change (an unauthorized write, on the account), an identity attribute change (attribute drift, on the identity) and a completed provisioning action (a closure signal). Each posts to the Scripted REST resource through an HTTP Request step. Read:

- The guide's [Gate 4](../../books/guides/ttm-servicenow-sailpoint.md#step-4-open-the-front-door), steps 1 and 2, and its [Validate (G4)](../../books/guides/ttm-servicenow-sailpoint.md#validate-g4-front-door) step.
- The implementation example's [Build 1](../../books/guides/snow-sailpoint-integration-kit.md#build-1-drift-to-a-typed-task).
- [Chapter 04: what exists](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#what-exists).

![Three workflows, one front door, from the ServiceNow and SailPoint kit: each SailPoint event has its own workflow, all three post to one ServiceNow front door, the finding holds the clock, and the close waits for the re-read.](../../images/diagrams/guides/art/snow-sailpoint-kit-pipeline.png){#fig-snow-sailpoint-kit-pipeline fig-alt="From an Alert to a Closed Task: SailPoint sees it. ServiceNow tracks it. Step 1, Something changed: SailPoint sees it. Step 2, A task opens: It has an owner and a due date. Step 3, A person fixes it: And says 'done' Step 4, Is it really done? A script looks again. Step 5, Now it closes: With proof. Not really done? The task opens again, and says what is still wrong. And a second look: Another script compares HR, Entra ID and SailPoint, and reports what does not match. Three SailPoint events each have a workflow that posts to one ServiceNow entry point. The third event, provisioning completed, is the signal to check a task before it closes."}

## Unit 3: Seeing the payload, and two fixes

*10 minutes*

SailPoint resolves the body's `.$` keys at run time, so until Chapter 04 the only way to see a payload was to run the workflow in a tenant. `workflow_payload.py` resolves them against a saved trigger input, derives the intended state the way the script does, checks it against the contract, and lists the input fields the body doesn't send. Running it found two gaps. Read:

- [Chapter 04: what this chapter adds](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#what-this-chapter-adds), for the tool, the fixtures and the two fixes.
- [Chapter 04: dangers](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#dangers).
- [Book 13, Chapter 10: native tools change state, they don't close findings](../../books/b13-governance/10-ticket-to-machine.md#native-tools-change-state-they-dont-close-findings).

![The same alert five times still makes one task.](../../images/diagrams/guides/art/snow-kit-same-alert.png){#fig-snow-kit-same-alert fig-alt="The Same Alert, Five Times: One task, not five. Without the rule: Five tasks. Five people look; Four waste their time. With the rule: One task. It counts to five; It adds a note each time. How does it know? Same source, same person, same kind of problem, and the first one is still open."}

## Unit 4: Exercise: Lab 1 (fixtures, no tenant)

*17 minutes*

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\ticket-to-machine-code\servicenow-sailpoint

# Step 1
python -m pytest -q -p no:cacheprovider tests/python/test_workflow_payload.py tests/python/test_contract.py

# Step 2
python clients/python/workflow_payload.py --trigger idn:native-change-account-updated --event tests/fixtures/events/native-change-account-updated.json

# Step 3
python clients/python/workflow_payload.py --trigger idn:identity-attributes-changed --event tests/fixtures/events/identity-attributes-changed.json

# Step 4
python clients/python/workflow_payload.py --trigger idn:post-provisioning --event tests/fixtures/events/provisioning-completed.json

# Step 5
node --test --test-name-pattern="attribute is in the key|multivalued" tests/servicenow/servicenow_scripts.test.js
```

:::

<!-- labs:end -->

You resolve each workflow against its event and run the two new script tests. [Chapter 04, Lab 1](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#lab-1-fixtures-no-tenant) explains each result.

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, the Python and Node.js commands included, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\ticket-to-machine-code\servicenow-sailpoint
```

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/ticket-to-machine-code/servicenow-sailpoint`; every step runs the same there. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. Run the chapter's tests.

   ```powershell
   python -m pytest -q -p no:cacheprovider tests/python/test_workflow_payload.py tests/python/test_contract.py
   ```

   Expected: a line of 11 dots, then `11 passed in` and the time the run took, which differs from run to run.

2. See what the native-change workflow posts.

   ```powershell
   python clients/python/workflow_payload.py --trigger idn:native-change-account-updated --event tests/fixtures/events/native-change-account-updated.json
   ```

   Expected output (the workflow name says provenance and the class is `unauthorized_write`: Book 03's unauthorized write is the kit's reading of Book 13's provenance drift):

   ```text
   Workflow: Drift to ServiceNow - native change (provenance)
   kind finding, drift_class unauthorized_write, system isc_account
   intended_state {"attributes": {"title": "Analyst"}, "entitlements_absent": [{"attribute": "proxyAddresses", "value": "smtp:ap-approver@contoso.example"}, {"attribute": "memberOf", "value": "CN=Payables Approvers,OU=Groups,DC=contoso,DC=example"}], "entitlements_present": []}
   contract: accepted: P2, priority 2, key sailpoint-isc|2c91800000000000000000000a1001ad|unauthorized_write
   input fields not sent: eventType
   ```

3. See the mover's finding.

   ```powershell
   python clients/python/workflow_payload.py --trigger idn:identity-attributes-changed --event tests/fixtures/events/identity-attributes-changed.json
   ```

   Expected output:

   ```text
   Workflow: Drift to ServiceNow - identity attributes changed (mover)
   kind finding, drift_class attribute_drift, system isc_identity
   intended_state {"attributes": {"department": "Finance"}}
   contract: accepted: P3, priority 3, key sailpoint-isc|2c9180000000000000000000000e1004|attribute_drift|department
   input fields not sent: none
   ```

4. See the closure signal.

   ```powershell
   python clients/python/workflow_payload.py --trigger idn:post-provisioning --event tests/fixtures/events/provisioning-completed.json
   ```

   Expected output:

   ```text
   Workflow: Drift to ServiceNow - provisioning completed (closure signal)
   kind closure_signal, drift_class -, system -
   contract: accepted
   input fields not sent: action, requester, sources, warnings
   ```

5. Run the two new script tests.

   ```powershell
   node --test --test-name-pattern="attribute is in the key|multivalued" tests/servicenow/servicenow_scripts.test.js
   ```

   Expected: two lines that start with `✔`, one per test, each ending with its run time; then these lines:

   ```text
   ℹ tests 2
   ℹ suites 0
   ℹ pass 2
   ℹ fail 0
   ℹ cancelled 0
   ℹ skipped 0
   ℹ todo 0
   ```

   and a last line, `ℹ duration_ms`, with the run's time.

**Check your work:** for each workflow and event, you can say what payload ServiceNow receives and what the re-read will check.

## Unit 5: Exercise: Lab 2 (your test instance)

*Not timed. Not run by the authors.*

Turn on Native Change Detection on one test source, build one HTTP Request step by hand and compare it with the kit's file, point it at a capture endpoint or your developer instance, change a monitored attribute, and confirm the payload matches `workflow_payload.py`'s output and that a repeat de-duplicates. Follow [Chapter 04, Lab 2](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#lab-2-a-sailpoint-sandbox-and-a-servicenow-developer-instance).

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 04, Lab 2](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#lab-2-a-sailpoint-sandbox-and-a-servicenow-developer-instance), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```bash
# Step 1: Turn on Native Change Detection
mkdir -p out
export SAILPOINT_API_BASE="https://<tenant>.api.identitynow.com"
export SAILPOINT_ACCESS_TOKEN=$(curl -s -X POST "$SAILPOINT_API_BASE/oauth/token" -d grant_type=client_credentials -d client_id="<ncd-client-id>" -d client_secret="<ncd-client-secret>" | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")
curl -s -H "Authorization: Bearer $SAILPOINT_ACCESS_TOKEN" -H "Accept: application/json" -o out/ncd-before.json "$SAILPOINT_API_BASE/v2025/sources/<source-id>/native-change-detection-config"
cat out/ncd-before.json
curl -s -w "\nHTTP %{http_code}\n" -X PUT -H "Authorization: Bearer $SAILPOINT_ACCESS_TOKEN" -H "Content-Type: application/json" -H "Accept: application/json" --data '{"enabled": true, "operations": ["ACCOUNT_UPDATED"], "allEntitlements": false, "allNonEntitlementAttributes": false, "selectedEntitlements": [], "selectedNonEntitlementAttributes": ["<attribute>"]}' "$SAILPOINT_API_BASE/v2025/sources/<source-id>/native-change-detection-config"
curl -s -w "\nHTTP %{http_code}\n" -X POST -H "Authorization: Bearer $SAILPOINT_ACCESS_TOKEN" -H "Accept: application/json" --form-string "disableOptimization=false" "$SAILPOINT_API_BASE/v2025/sources/<source-id>/load-accounts"

# Step 2: Build one HTTP Request step by hand
python - sailpoint/workflows/drift-to-servicenow.json "<exported-workflow.json>" <<'EOF'
import json, sys
def http_attrs(o, found):
    if isinstance(o, dict):
        if o.get("actionId") == "sp:http":
            found |= set(o.get("attributes", {}))
        for v in o.values():
            http_attrs(v, found)
    elif isinstance(o, list):
        for v in o:
            http_attrs(v, found)
    return found
kit = http_attrs(json.load(open(sys.argv[1], encoding="utf-8")), set())
exported = http_attrs(json.load(open(sys.argv[2], encoding="utf-8")), set())
print("only in the kit's file:", sorted(kit - exported))
print("only in your export:", sorted(exported - kit))
EOF

# Step 3: Point the step at a capture endpoint first
python clients/python/workflow_payload.py --trigger idn:native-change-account-updated --event "<trigger-input.json>"

# Step 4: Repeat the change
export SN_ACCESS_TOKEN=$(curl -s -X POST "https://<instance>.service-now.com/oauth_token.do" -d grant_type=client_credentials -d client_id="<verifier-client-id>" -d client_secret="<verifier-client-secret>" | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")
curl -s -H "Authorization: Bearer $SN_ACCESS_TOKEN" -H "Accept: application/json" "https://<instance>.service-now.com/api/now/table/u_identity_finding?sysparm_query=u_source=sailpoint-isc&sysparm_fields=number,u_dedupe_key,u_occurrences"

# Step 5: Back it out
export SAILPOINT_API_BASE="https://<tenant>.api.identitynow.com"
export SAILPOINT_ACCESS_TOKEN=$(curl -s -X POST "$SAILPOINT_API_BASE/oauth/token" -d grant_type=client_credentials -d client_id="<ncd-client-id>" -d client_secret="<ncd-client-secret>" | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")
python -c "import json; s=json.load(open('out/ncd-before.json')); print(json.dumps(s if 'enabled' in s else {'enabled': False}))" | curl -s -w "\nHTTP %{http_code}\n" -X PUT -H "Authorization: Bearer $SAILPOINT_ACCESS_TOKEN" -H "Content-Type: application/json" -H "Accept: application/json" --data @- "$SAILPOINT_API_BASE/v2025/sources/<source-id>/native-change-detection-config"
rm -f out/ncd-before.json
unset SAILPOINT_API_BASE SAILPOINT_ACCESS_TOKEN

# Step 5: Back it out
unset SN_ACCESS_TOKEN
```
:::

<!-- labs:end -->

- **You need:** a SailPoint sandbox tenant, the developer instance from Modules 1 and 2, and the workflow client from Module 2's Lab 2. The ServiceNow endpoint has to be reachable from SailPoint's cloud.
- **Back it out:** step 5 disables and deletes the workflow, turns Native Change Detection off if you turned it on, restores the test attribute, deletes the findings and removes the workflow client.

## Unit 6: Knowledge check

*5 minutes*

1. Before Chapter 04's fix, what did a native change to only a multivalued attribute, such as a proxy address, produce?
   a. A 400 from the Scripted REST resource.
   b. A finding whose intended state named nothing, so a re-read would find nothing to disagree with.
   c. Two findings for the same account.

2. Why does the de-duplication key now end in the attribute?
   a. Two attributes drifting on one user were folded into one record, and the second finding's intended state was lost.
   b. ServiceNow requires the attribute name in every key.
   c. It makes the key unique across tenants.

3. For an Identity Attributes Changed event that moved Erin's department to Finance, what intended state does the finding carry?
   a. The old value, to be reverted.
   b. The new value, `{"department": "Finance"}`, to be kept.
   c. An empty intended state, for a person to set.

4. What does `workflow_payload.py` do with a body path more complex than `$.a.b`?
   a. Refuses it, because the tool isn't a JSONPath engine.
   b. Sends it to SailPoint to resolve.
   c. Leaves the field empty and continues.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** The workflow didn't send `multiValueAttributeChanges`. See fix 1 in [Chapter 04: what this chapter adds](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#what-this-chapter-adds).
2. **a.** See fix 2 in [Chapter 04: what this chapter adds](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#what-this-chapter-adds).
3. **b.** An attribute change is kept; a native change is reverted. See [Chapter 04: what exists](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#what-exists) and step 3 of its Lab 1.
4. **a.** Only simple paths are resolved. See [Chapter 04: what this chapter adds](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#what-this-chapter-adds).
:::

## Unit 7: Summary

*2 minutes*

You saw the exact payload each ISC workflow sends, the intended state each finding carries, and the two fixes that keep a finding from reaching the re-read with nothing to check.

**Evidence an ISSO keeps from this module:** the ServiceNow finding with its origin and raw event; the finding records, one per drifting attribute; and the pull request and test run for any workflow change (Chapter 04). Before shipping, work through the [Chapter 04 checklist](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#checklist).

::: {.callout-tip}
## Continue the path
[Previous: Module 4](04-sources-and-starting-drift.md) · [Learning path](index.md) · [Next: Module 6, Actuation and the re-read rule →](06-actuation-and-the-re-read.md)
:::
