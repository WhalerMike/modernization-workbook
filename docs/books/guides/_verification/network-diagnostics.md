# Verification — Guide: Network Path Diagnostics

First draft, 2026-12-24, with the kit `examples/network-diagnostics`. It replaces the draft pages of pull request #1046 under `docs/operational-guides/network-diagnostics-kit/`. No person has reviewed it yet.

**How the Learn pages were read.** Through a page-reading service that returned summaries of stored copies, not the live pages. Open each one before approving this guide.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | The connectivity test has Copilot HTTP, WebSocket and latency tests; above 250 ms may be slower | Checks table, Step 2 | supported by the summary; recheck live | `nd-tool` |
| 2 | The test flags certificates Microsoft didn't issue, on Optimize and Allow endpoints | Checks table | supported by the summary; recheck live | `nd-tool` |
| 3 | GCC is supported, Copilot tests included; public report sharing is off | Government cloud | supported by the summary; Book 10 Ch04 and Ch09 agree on GCC and sharing | `nd-tool` |
| 4 | Microsoft says not to decrypt Microsoft 365 and Copilot traffic | Step 1 | supported by the summary of a copy dated 2026-12-23 | `nd-tls` |
| 5 | TLS 1.3 encrypts the server certificate | What each check shows | supported: section 1.2 says every handshake message after ServerHello is encrypted; also seen in the lab captures | `nd-rfc` |
| 6 | Issuer organizations are Microsoft Corporation and DigiCert Inc | Kit profile | **inferred** from CA names on a page about Azure service endpoints; confirm on an uninspected path | profile `issuer_note` |
| 7 | More than 25 ms is tied to a distance over 500 miles | Kit profile | from Book 10 Ch04's quotation; applying it to resolvers is design guidance | `nd-tool` |
| 8 | Worked example figures | Worked example | reproduced from `sample-case/evidence`; simulated, unloaded, open-source proxy | the kit |
| 9 | SC-7(4) and CA-7 support | Requirements | program's reading; Book 13 Appendix A describes both controls | Book 13 |
| 10 | `Get-PacFile` type 1 sends Optimize direct; type 2 sends Optimize and Allow | PAC section | supported by the summary; recheck live | `nd-pac` |
| 11 | Microsoft says not to build the bypass list from traces | PAC section | supported by the summary of a copy dated 2026-12-23 | `nd-tls` |
| 12 | The highest-priority category wins when an address is in two sets | Kit | Book 09 Ch12 quotes it | Book 09 |
| 13 | PAC run results | Worked example | reproduced from `sample-case-pac/evidence`; headless Chrome, simulated proxy, fictional list | the kit |

## Not proven

- No run against a live tenant, a commercial inspection device or an agency network.
- `STREAM-FIRST-BYTE` needs an address known to stream. No public Copilot address for that purpose was identified; an agency can host a test service behind the same inspection policy.
- The PAC checks haven't been run on a `Get-PacFile` output or the live endpoint list, and `pac_eval.js` is this kit's own version of the PAC functions, not a browser's.
- The 20 ms handshake and 80% streaming thresholds are design guidance.
