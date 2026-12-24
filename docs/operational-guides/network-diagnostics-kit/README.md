# Evidence-Driven Network Diagnostics Kit (FMW-EDND)

**Status:** Proposed implementation kit. **Task:** FMW-EDND-TD-001.

## Purpose

This operational kit establishes a reusable method to diagnose network and service-connectivity problems using authoritative requirements, observed evidence, AI-assisted interpretation, and human review. Wireshark/TShark is one evidence collector, not the organizing principle of the kit. The first workload profile is Microsoft 365 Copilot; other Microsoft 365 and modernization workloads can use the same evidence model.

## Entry path

1. Select a workload profile and document the user-reported symptom, site, time window, and permitted scope.
2. Identify authoritative service requirements and their revision or retrieval dates.
3. Collect permitted diagnostic observations, recording tool version, timestamp, collection limitations, and sensitivity.
4. Normalize observations using [the evidence contract](evidence-contract.md).
5. Generate findings separately from observations. Assign confidence to the narrowly stated finding, not automatically to its hypothesized root cause.
6. Have an authorized reviewer validate the evidence and approve any consequential action.

## Components

- [Task definition and phased implementation](task-definition.md)
- [Evidence and findings contract](evidence-contract.md)
- [Evidence JSON Schema](schemas/evidence.schema.json)
- [Finding JSON Schema](schemas/finding.schema.json)
- [Copilot connectivity pilot profile](copilot-connectivity.md)
- [Copilot repeatable workflow](copilot-pilot-workflow.md)
- [Validation plan](validation-plan.md)

## Operating constraints

Packet captures can contain sensitive data. Collection must be authorized, scoped, minimized, and retained under applicable policy. AI may suggest interpretations or additional tests but must not invent measurements, silently claim root cause, or make production changes. A network connectivity pass does not establish identity authorization, licensing, service health, or regulatory compliance.

## FMW integration

This is a cross-cutting operational kit. Planned cross-references include network SD-WAN, DNS/DHCP/IPAM, Global Secure Access, Zero Trust assessment, identity, endpoint management, and compliance evidence. The Operational Guides README links to this kit. Broader generated topic-hub integration should be made through its source data and generator, not by hand-editing generated pages.

## Sources

- [Microsoft 365 network connectivity test tool](https://<scrubbed-url-domain>/en-us/microsoft-365/networking/office-365-network-mac-perf-onboarding-tool?view=o365-worldwide#microsoft-365-copilot-http-connectivity)
- [Wireshark-MCP community integration example](https://<scrubbed-url-domain>/bx33661/Wireshark-MCP) (not an official Wireshark AI capability)
