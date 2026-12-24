# Pilot Profile: Microsoft 365 Copilot Connectivity

**Profile ID:** FMW-NET-M365-COPILOT-001  
**Status:** Proposed pilot, not an executed test.

## Authoritative baseline

Microsoft documents Copilot-specific tests in the Microsoft 365 network connectivity test tool for HTTP endpoint connectivity, WebSocket (WSS) enablement, and latency. The documentation notes that average latency above **250 ms** may result in a slower Copilot experience. Confirm current endpoints and requirements from Microsoft documentation when running an investigation.

Source: [Microsoft 365 network connectivity test tool](https://<scrubbed-url-domain>/en-us/microsoft-365/networking/office-365-network-mac-perf-onboarding-tool?view=o365-worldwide#microsoft-365-copilot-http-connectivity).

## Proposed diagnostic workflow

1. Record symptom, affected location, client context, time window, and authorization to collect.
2. Run the Microsoft 365 network connectivity test and retain the report reference and observed HTTP/WSS/latency results.
3. Where permitted and useful, collect scoped Wireshark/TShark packet observations and supporting DNS, proxy, VPN, or firewall telemetry.
4. Normalize observations into FMW-NET-EVIDENCE-001 records.
5. Produce FMW-NET-FINDING-001 findings with evidence IDs, requirement references, uncertainty, and recommended validation.
6. Require human review before changing firewall, proxy, VPN, or other production configuration.

## Example interpretation

If the Microsoft WSS test fails, the observed failed test may be **C3** when the report directly establishes that result. The root cause remains **C0** unless further evidence identifies the mechanism. Do not attribute the failure to a firewall merely because a firewall exists on the path.

## Expansion targets

Future workload profiles may address Teams, Exchange Online, SharePoint Online, OneDrive, Entra ID, Intune, and Defender. Each requires workload-specific authoritative references and test validation; this pilot does not imply those profiles are already implemented.
