# Evidence and Finding Contract

**Status:** Proposed schema definitions, not implemented validation code.

## Evidence record: FMW-NET-EVIDENCE-001

Required fields:

| Field | Meaning |
| --- | --- |
| `evidence_id` | Unique record identifier |
| `collection_time_utc` | Observation timestamp in UTC |
| `collector_id`, `collector_version` | Tool identity and version |
| `workload`, `environment`, `source_context`, `target` | Scope of observation |
| `test_id` | Diagnostic test identifier |
| `expected_result`, `observed_result` | Requirement and measured observation, kept distinct |
| `result_status` | Pass, Fail, Warning, or Inconclusive |
| `authoritative_reference` | Source and applicable requirement |
| `artifact_reference`, `integrity_hash` | Retained artifact and integrity metadata |
| `sensitivity`, `limitations` | Handling classification and collection limits |

## Finding record: FMW-NET-FINDING-001

Required fields: `finding_id`, `finding_statement`, `supporting_evidence`, `conflicting_evidence`, `requirement_reference`, `confidence_level`, `alternative_explanations`, `recommended_validation`, `recommended_action`, and `reviewer_status` (Pending, Accepted, Rejected, or Revised).

## Confidence policy

| Level | Meaning |
| --- | --- |
| C0: Insufficient evidence | No defensible conclusion available. |
| C1: Possible | Limited evidence suggests a plausible explanation. |
| C2: Supported | Multiple meaningful observations support the explanation; uncertainty remains. |
| C3: Confirmed | Direct evidence or controlled validation establishes the narrowly stated finding. |

Confidence is not calculated by counting tools. Shared dependencies may make observations correlated rather than independent. Confirming a failed test does **not** confirm why it failed. Conflicting evidence and known blind spots must be reported.

## Validation requirements

Future JSON schemas must enforce required fields, enumerations, timestamp syntax, stable references, and evidence-to-finding linkage. Until those validators exist, records are illustrative specifications only.
