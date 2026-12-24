# Task Definition: FMW Evidence-Driven Network Diagnostics

**Task ID:** FMW-EDND-TD-001  
**Status:** Proposed  
**Type:** Cross-cutting operational kit

## Objective

Implement an evidence-driven network diagnostics capability that combines authoritative requirements, multiple diagnostic collectors (including Wireshark/TShark), normalized evidence, AI-assisted findings, and human-reviewed actions. Start with Microsoft 365 Copilot HTTP, WSS, and latency connectivity, then expand to other workloads.

## Phases and acceptance gates

| Phase | Work | Exit gate |
| --- | --- | --- |
| 1 | Governance and architecture | Requirements, observations, findings, and actions explicitly separated; handling policy documented. |
| 2 | Collection interfaces | At least two collectors can produce compatible evidence records. |
| 3 | Evidence normalization | Provenance, timestamps, artifacts, limitations, and integrity retained. |
| 4 | AI-assisted investigation | Findings link to evidence and requirements; unsupported claims remain hypotheses. |
| 5 | Workload profiles | Copilot pilot and reusable profile structure; later profiles validated individually. |
| 6 | Operational validation | Controlled positive, negative, and insufficient-evidence cases reviewed and reproducible. |

## Deliverables

1. Architecture and collector interface contract.
2. Machine-readable evidence and finding schemas with validation rules.
3. C0–C3 confidence policy.
4. Copilot diagnostic profile and repeatable procedure.
5. Evidence-linked report with human reviewer disposition.
6. Workload expansion and FMW cross-reference plan.

## Constraints

Collection requires authorization and minimization. AI findings are advisory and must distinguish symptom from root cause. Changes to production security or networking require human approval. Evidence may support a compliance assessment but is not itself authorization or proof of compliance.
