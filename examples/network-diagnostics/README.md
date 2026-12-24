# Network diagnostics kit

Tests a network path from a client, keeps each result as a hashed evidence record, and checks that findings don't claim more than the evidence supports. It is the code behind the guide [Network Path Diagnostics](../../docs/books/guides/network-diagnostics.md).

Tested on a simulated network and by its own test suite, not against a live tenant or an agency network. It opens ordinary TLS connections and changes no settings. This is the workbook's own code; an agency reviews and maintains its copy.

## Layout

```
ednd.py                             probe, handshake, pac, record, validate, report
ednd_pac.py, pac_eval.js            the PAC comparison, and the script that asks a PAC file for its decisions
Send-EdndEvidence.ps1               hands a case's evidence to PRTG, Splunk or Log Analytics
Get-ThousandEyesEvidence.ps1        turns ThousandEyes web test results into evidence
config/profile.m365-copilot.json    the workload profile: expected issuers, thresholds and their basis
config/requirements.json            the controls each test's evidence can support
schema/                             the evidence and finding records (JSON Schema 2020-12)
sample-case/                        a complete simulated case, with its report
sample-case-pac/                    a simulated PAC case, with its PAC files and fictional endpoint list
tests/                              the test suite; needs no network
```

## Placeholders

| Placeholder | What it is |
|---|---|
| `<site>` | A neutral label for the site, such as `site-a` |
| `<host>` | The service name to test, from Microsoft's current endpoint list |
| `<resolver-1>`, `<resolver-2>` | IP addresses of the DNS resolvers to compare |
| `<report-file>`, `<tool-version>` | The connectivity test's report, saved from the browser (a PDF, for example), and the tool's version or the date you ran it |
| `<observed>`, `<status>` | The result as the report states it; `Pass`, `Fail`, `Warning` or `Inconclusive` |
| `<guid>` | Any GUID you generate; the endpoint web service asks for one |
| `<pac-url>` | The address the first command below prints |
| `<list-version>` | The version the web service returned |
| `<proxy-port>` | The port clients use to reach the proxy, such as 8080 |
| `<capture-file>` | An authorized packet capture taken at the client |
| `<test-id>` | The number of an HTTP Server test in ThousandEyes |
| `<splunk-host>` | The server that runs Splunk's HTTP Event Collector |
| `<ingestion-endpoint>`, `<dcr-id>` | The logs ingestion address and immutable ID of your data collection rule |

## Lab 1: the sample case, no network

From `examples/network-diagnostics`, with Python 3.9 or later:

```bash
python -m pip install jsonschema
python ednd.py validate --case sample-case
```

```text
10 evidence record(s), 4 finding(s), 0 problem(s)
```

Read [`sample-case/report.md`](sample-case/report.md) next. Its two paths differ by one inspecting proxy.

The PAC check needs Node.js. Run it on the faulty sample file:

```bash
python ednd.py pac --case out/lab1-pac --pac sample-case-pac/inputs/faulty.pac --endpoints sample-case-pac/inputs/endpoints.json --endpoints-version simulated-1 --source-context "Lab 1" --environment lab --data-origin simulated
```

```text
Fail         PAC-COVERAGE         4 addresses checked; sent to the proxy but listed as direct: *.files.contoso.example
```

## Lab 2: a real path

Get authorization first. Run the probe from an affected client:

```bash
python ednd.py probe --case out/<site> --host <host> --resolver <resolver-1> --resolver <resolver-2> --source-context "<site> client" --environment test
```

Keep Microsoft's connectivity test report as evidence. Run the Copilot tests in a browser, because the published test list for the command-line version doesn't name them:

```bash
python ednd.py record --case out/<site> --label m365 --artifact <report-file> --collector M365-connectivity-test-web --tool-version <tool-version> --test-id M365-COPILOT-WSS --target <host> --expected "WebSocket connects" --observed "<observed>" --status <status> --reference "https://learn.microsoft.com/microsoft-365/enterprise/office-365-network-mac-perf-onboarding-tool" --limitation "One client at one time" --source-context "<site> client"
```

If you hold an authorized capture, export only the handshake fields, then read them:

```bash
tshark -r <capture-file> -Y "tcp.flags.syn==1 || tls.handshake.type==1 || tls.handshake.type==2" -T fields -E header=y -e tcp.stream -e frame.time_epoch -e tcp.flags.syn -e tcp.flags.ack -e tls.handshake.type > handshakes.tsv
python ednd.py handshake --case out/<site> --fields handshakes.tsv --source-context "<site> client"
```

### Check the PAC file

On a client, in PowerShell 7, find the PAC file's address, then save the file and the current endpoint list:

```powershell
(Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings').AutoConfigURL
Invoke-WebRequest '<pac-url>' -OutFile deployed.pac
Invoke-WebRequest 'https://endpoints.office.com/endpoints/worldwide?ClientRequestId=<guid>' -OutFile endpoints.json
(Invoke-RestMethod 'https://endpoints.office.com/version/worldwide?ClientRequestId=<guid>').latest
```

The first command prints nothing if policy or automatic discovery sets the PAC file; ask whoever manages the browser. Then compare the two files:

```bash
python ednd.py pac --case out/<site> --pac deployed.pac --endpoints endpoints.json --endpoints-version <list-version> --policy 1 --source-context "<site> client"
```

To check routes as well, export the connection fields from an authorized capture. Use a new `--label`, because evidence is never overwritten:

```bash
tshark -r <capture-file> -d tcp.port==<proxy-port>,http -Y "tls.handshake.type==1 || http.request.method==CONNECT" -T fields -E header=y -e tcp.stream -e frame.time_epoch -e ip.dst -e ipv6.dst -e tcp.dstport -e tls.handshake.extensions_server_name -e http.request.method -e http.request.uri > routes.tsv
python ednd.py pac --case out/<site> --label pac-routes --pac deployed.pac --endpoints endpoints.json --endpoints-version <list-version> --policy 1 --fields routes.tsv --source-context "<site> client"
```

`routes.tsv` holds every name the client connected to. The kit records only names on the endpoint list and counts the rest, so delete `routes.tsv` under your handling policy.

In Windows PowerShell 5.1, `>` writes UTF-16, which the kit can't read. Use PowerShell 7.

Write findings in `out/<site>/findings/`, using the sample case's as a pattern, then check the case and write its report:

```bash
python ednd.py report --case out/<site>
```

`report` stops if any record or finding has a problem. A case can hold site names and addresses, so keep `out/` out of Git (the kit's `.gitignore` does) and follow your handling policy.

## Use ThousandEyes results

If you already run Cisco ThousandEyes, read its results instead of probing the same paths again. `Get-ThousandEyesEvidence.ps1` is read-only and runs in Windows PowerShell 5.1 or PowerShell 7. For each agent, it records who issued the certificate the agent saw. **It's tested on made-up results in Cisco's documented format, not against a live ThousandEyes account.**

Try it on the sample first:

```powershell
.\Get-ThousandEyesEvidence.ps1 -CasePath out\te-sample -TargetHost service.contoso.example -InputPath tests\fixtures\thousandeyes-http-server.json -DataOrigin simulated -Environment lab
```

```text
Pass         ThousandEyes agent site-a (1001)        Issuer: Microsoft Azure RSA TLS Issuing CA 03; read in 2 of 2 rounds
Fail         ThousandEyes agent site-b (1002)        Issuer: Contoso Inspection CA; read in 2 of 2 rounds; not on the list in 2
```

The other two sample agents show an inspecting proxy on only some rounds, and a test that got no certificate.

For real results, put a read-only API token in the environment variable `EDND_TE_TOKEN` from your secret store. Use `https://api.thousandeyes.com/v7` for the commercial edition:

```powershell
.\Get-ThousandEyesEvidence.ps1 -CasePath out\te -TargetHost <host> -ApiBase https://api.thousandeyes.us/v7 -TestId <test-id> -Window 12h
```

- **Fail** means the issuer isn't in the profile's `issuer_names`. Either something re-signed TLS, or Microsoft added an authority. Check a path you know isn't inspected before you rely on it.
- **An agent isn't a user.** The result matches a user's path only if the agent uses the same network, proxy and PAC file.
- `-TargetHost` is the host the test ends at. If the test follows a redirect to another host, name that one.
- The artifact holds agent names and addresses. Keep it in `out/`, which Git ignores.

## Send results to a monitoring tool

`Send-EdndEvidence.ps1` runs in Windows PowerShell 5.1 or PowerShell 7. It sends evidence records, never findings, because a person reviews those first. **It's tested against a local web server and the documented formats, not against a live PRTG, Splunk or Azure service.** Get the destination approved: records hold host names and addresses.

**PRTG.** Copy the script to the `Custom Sensors\EXEXML` folder on the probe and add an EXE/Script Advanced sensor with these parameters:

```powershell
.\Send-EdndEvidence.ps1 -CasePath out\<site> -Target Prtg -MaxAgeMinutes 90
```

The sensor shows an error when a check fails, when any test's newest result is too old, or when the case can't be read. Use one case for each site. PRTG applies the limits only when it first creates a channel, so change them in PRTG afterward.

**Splunk and Log Analytics.** Without `-Send`, the script prints what it would send:

```powershell
.\Send-EdndEvidence.ps1 -CasePath out\<site> -Target Splunk -Uri https://<splunk-host>:8088
.\Send-EdndEvidence.ps1 -CasePath out\<site> -Target LogAnalytics -Uri https://<ingestion-endpoint> -DcrImmutableId <dcr-id>
```

To send, put the token in the environment variable `EDND_SEND_TOKEN` from your secret store and add `-Send`. For Log Analytics that's a bearer token for `https://monitor.azure.com`, or `https://monitor.azure.us` in Azure Government. Create the table and data collection rule first, with columns named as in the preview; `measurements` is dynamic.

Sending a case twice stores its records twice. `record_id` is the hash of the saved record, so use it to remove repeats and to trace a row back to its file.

## Limits

- The probe connects directly. It doesn't follow a configured proxy or PAC file, so on a client that uses one it tests a different path from the browser's.
- `pac` runs the PAC file's code in Node.js. Use it only on a file your agency deploys or generated.
- `pac` doesn't resolve names. A decision that depends on DNS is reported as not settled.
- Use `--streaming --path <path>` only for an address you know streams its response.
- The expected issuer names are inferred, as `config/profile.m365-copilot.json` explains. Confirm them on a path that isn't inspected.
- The hash shows an artifact changed after collection. It doesn't prove who collected it, and someone who can edit both files can defeat it.

## Tests

```bash
python -m pip install pytest cryptography jsonschema
python -m pytest tests
```

The PowerShell scripts' tests are skipped when PowerShell isn't installed.

```text
63 passed
```
