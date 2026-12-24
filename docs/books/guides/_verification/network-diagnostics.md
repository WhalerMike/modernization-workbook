# Verification — Guide: Network Path Diagnostics

First draft, 2026-12-24, with the kit `examples/network-diagnostics`. It replaces the draft pages of pull request #1046 under `docs/operational-guides/network-diagnostics-kit/`. No person has reviewed it yet.

**How the Learn pages were read.** The first draft used summaries of stored copies. On 2026-12-24 every Microsoft page below was opened live in a browser and its full text was checked against the claims. Claude did the recheck; a person still has to approve the guide. Five of the pages showed "Last updated on 12/15/2026"; the certificate authority page showed 09/10/2026.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | The connectivity test has Copilot HTTP, WebSocket and latency tests; above 250 ms may be slower | Checks table, Step 2 | supported live. **Corrected:** the command-line version's published test list names no Copilot tests, so the guide and README now say to use a browser | `nd-tool` |
| 2 | The test flags certificates Microsoft didn't issue, on Optimize and Allow endpoints | Checks table | supported live | `nd-tool` |
| 3 | GCC is supported, Copilot tests included; public report sharing is off | Government cloud | supported live, in the feature table; Book 10 Ch04 and Ch09 agree | `nd-tool` |
| 4 | Microsoft doesn't support decrypting Microsoft 365 and Copilot traffic | Step 1 | supported live; wording strengthened to match | `nd-tls` |
| 5 | TLS 1.3 encrypts the server certificate | What each check shows | supported: section 1.2 says every handshake message after ServerHello is encrypted; also seen in the lab captures | `nd-rfc` |
| 6 | Issuer organizations are Microsoft Corporation and DigiCert | Kit profile | **still inferred.** The live page lists only Microsoft, DigiCert and GeoTrust CAs, GeoTrust's from DigiCert's server, but no organization names, and it covers Azure service endpoints. Added the "DigiCert, Inc." spelling. Confirm on an uninspected path | profile `issuer_note` |
| 7 | More than 25 ms is tied to a distance over 500 miles | Kit profile | supported live. The page also flags a resolver over 500 miles away, but gives no latency for it, so using 25 ms there is design guidance | `nd-tool` |
| 8 | Worked example figures | Worked example | reproduced from `sample-case/evidence`; simulated, unloaded, open-source proxy | the kit |
| 9 | SC-7(4) and CA-7 support | Requirements | program's reading; Book 13 Appendix A describes both controls | Book 13 |
| 10 | `Get-PacFile` type 1 sends Optimize direct; type 2 sends Optimize and Allow | PAC section | supported live | `nd-pac` |
| 11 | Microsoft says not to build Microsoft 365 definitions from network traces | PAC section | supported live; reworded from "bypass list" to match | `nd-tls` |
| 12 | The highest-priority category wins when an address is in two sets | Kit | supported live on the IP address and URL web service page; Book 09 Ch12 quotes it | Book 09 |
| 13 | PAC run results | Worked example | reproduced from `sample-case-pac/evidence`; headless Chrome, simulated proxy, fictional list | the kit |
| 14 | Signed-in reports go to the tenant's administrators and, by default, to Microsoft employees without personal identification | Step 2 | supported live; added in the recheck | `nd-tool` |
| 15 | Bypassing decryption and bypassing a proxy are separate decisions | PAC section | supported live; added in the recheck | `nd-tls` |
| 16 | Microsoft recommends bypassing proxies for all required endpoints | PAC section | supported live; added in the recheck | `nd-principles` |
| 17 | Connection Monitor: sources, destinations, test groups, states, 750 ms default, storage, scale limits, government cloud support | Continuous monitoring | supported live, full page read 2026-12-24 (last updated 11/17/2026) | `nd-cm` |
| 18 | The diagram's non-Azure agent label is out of date | Continuous monitoring | supported live: the page says only Azure Arc-enabled on-premises hosts are supported as sources and the Log Analytics agent no longer is. The same page still mentions Log Analytics agents in its diagnosis section | `nd-cm` |
| 19 | Connection Monitor has the TCP blind spot and doesn't check PAC files | Continuous monitoring | **the program's reasoning**, from how the page says it measures round-trip time; not tested | `nd-cm` |
| 20 | 1,500 offices need at least 15 monitors | Continuous monitoring | arithmetic, one source an office; the limit's wording may count sources and destinations together, which would need more | `nd-cm` |
| 21 | ThousandEyes web test results include the certificate issuer each agent saw | Continuous monitoring | confirmed on Cisco's page: `issuerName`, returned with `expand=certificate`; the page doesn't say whether it's a common name, and its example is one | `nd-te` |
| 22 | An issuer can be checked against Microsoft's published list | Continuous monitoring | names copied from Microsoft's page into the profile; the page describes Azure endpoints, so confirm them on a path that isn't inspected | `nd-te` |

## Not proven

- No run against a live tenant, a commercial inspection device or an agency network.
- `STREAM-FIRST-BYTE` needs an address known to stream. No public Copilot address for that purpose was identified; an agency can host a test service behind the same inspection policy.
- The PAC checks haven't been run on a `Get-PacFile` output or the live endpoint list, and `pac_eval.js` is this kit's own version of the PAC functions, not a browser's.
- The 20 ms handshake and 80% streaming thresholds are design guidance.
- `Get-ThousandEyesEvidence.ps1` hasn't been run against a live ThousandEyes account, and Cisco's result page names only the commercial server.
