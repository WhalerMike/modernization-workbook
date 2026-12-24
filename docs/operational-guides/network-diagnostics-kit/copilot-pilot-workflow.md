# Copilot Connectivity: Repeatable Diagnostic Workflow

**Status:** Proposed operating procedure; no production test has been run.  
**Profile:** FMW-NET-M365-COPILOT-001.

## Preconditions

- An authorized operator defines the client, site, time window, test scope, and data retention policy.
- The operator verifies the current [Microsoft 365 network connectivity test guidance](https://<scrubbed-url-domain>/en-us/microsoft-365/networking/office-365-network-mac-perf-onboarding-tool?view=o365-worldwide#microsoft-365-copilot-http-connectivity) and records the reference date.
- The operator confirms whether reports can be uploaded to the tenant and whether a scoped packet capture is permitted. Avoid capturing credentials or unnecessary payloads.

## Collection and analysis

1. Record the symptom and affected workload. Do not presume a network root cause.
2. From the affected network, run the Microsoft 365 connectivity test. Record Copilot HTTP, WSS, and latency observations as reported; preserve the original report under the approved handling policy.
3. If a network-path explanation requires more evidence, use approved DNS, proxy, VPN, firewall, or scoped Wireshark/TShark observations. Do not initiate unauthorized capture or scanning.
4. Create one evidence record per discrete observation using `schemas/evidence.schema.json`. Record collection timestamp, collector version, exact observed result, reference, artifact hash, sensitivity, and limitations.
5. Create separate finding records using `schemas/finding.schema.json`. Link supporting and conflicting evidence IDs and the applicable Microsoft requirement.
6. Assign C0–C3 to each narrowly worded finding. Distinguish the confirmed outcome of a test from any proposed root cause.
7. Request reviewer disposition and document additional tests or change approval. No automatic production remediation.

## Diagnostic decision examples

| Observation | Defensible finding | What remains unproven |
| --- | --- | --- |
| WSS test reports failure | WSS connectivity failed for the tested client and time window | Which intermediary or condition caused it |
| HTTP test reports failure | Tested HTTP endpoint connectivity failed | Whether the failure affects all Copilot functionality |
| Measured latency exceeds the documented 250 ms concern threshold | The measured value exceeds that performance threshold | That network latency is the only cause of a user's experience |
| All connectivity tests pass | The tested paths passed at that time | Licensing, authorization, app health, and other paths |

## Acceptance criteria

- Original observations and references are retained; summaries are not substituted for raw results.
- Records validate against the corresponding schemas, including date-time format checking.
- Findings reference existing evidence IDs; cross-record links and artifact hashes are verified separately from JSON Schema validation.
- A reviewer can distinguish test outcome, hypothesis, confidence, limitations, and recommended next validation.
- Controlled negative and insufficient-evidence cases do not produce fabricated root-cause conclusions.

## Boundaries

These schemas validate record structure, not truth, independence, compliance, or causal inference. They do not implement collectors, an AI engine, or a report uploader. Current deployment authorization and source-of-truth decisions remain external to this pilot.
