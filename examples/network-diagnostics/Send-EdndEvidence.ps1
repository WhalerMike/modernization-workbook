#Requires -Version 5.1
<#
.SYNOPSIS
    Hands a case's evidence records to a monitoring tool: PRTG, Splunk or a Log Analytics workspace.
.DESCRIPTION
    Prtg prints the sensor JSON, which PRTG reads from the script's output. Splunk and LogAnalytics print what they
    would send, and send it only with -Send. The token comes from the environment variable EDND_SEND_TOKEN, never from
    a parameter. The saved record stays the source of truth: each copy carries record_id, the SHA-256 of its file.
    The script refuses a case whose artifacts don't match their hashes, records marked controlled (unless
    -AllowControlled) and records that aren't observed (unless -AllowSimulated). It never sends findings.
.EXAMPLE
    .\Send-EdndEvidence.ps1 -CasePath out\site-a -Target Prtg -MaxAgeMinutes 90
.EXAMPLE
    .\Send-EdndEvidence.ps1 -CasePath out\site-a -Target Splunk -Uri https://splunk.example:8088
.EXAMPLE
    .\Send-EdndEvidence.ps1 -CasePath out\site-a -Target LogAnalytics -Uri https://<ingestion-endpoint> -DcrImmutableId <dcr-id> -Send
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$CasePath,
    [Parameter(Mandatory)][ValidateSet('Prtg', 'Splunk', 'LogAnalytics')][string]$Target,
    [string]$Uri,
    [string]$DcrImmutableId,
    [string]$StreamName = 'Custom-NetworkDiagnostics_CL',
    [ValidateRange(1, 525600)][int]$MaxAgeMinutes = 90,
    [switch]$AllowSimulated,
    [switch]$AllowControlled,
    [switch]$Send
)
$ErrorActionPreference = 'Stop'

function Get-UtcTime($Value) {
    # PowerShell 7 turns the time into a DateTime while reading JSON; Windows PowerShell 5.1 leaves text.
    if ($Value -is [DateTime]) { return $Value.ToUniversalTime() }
    [DateTime]::Parse($Value, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]'AssumeUniversal, AdjustToUniversal')
}

function Read-EdndCase {
    $root = (Resolve-Path -LiteralPath $CasePath).ProviderPath
    $folder = Join-Path $root 'evidence'
    if (-not (Test-Path -LiteralPath $folder)) { throw "No evidence folder in the case." }
    $files = @(Get-ChildItem -LiteralPath $folder -Filter '*.json' -File | Sort-Object Name)
    if (-not $files.Count) { throw 'The case has no evidence records.' }
    $prefix = $root.TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
    foreach ($file in $files) {
        $r = [IO.File]::ReadAllText($file.FullName) | ConvertFrom-Json
        $artifact = [IO.Path]::GetFullPath((Join-Path $root $r.artifact_reference))
        if (-not $artifact.StartsWith($prefix, [StringComparison]::Ordinal)) { throw "$($r.evidence_id): the artifact is outside the case." }
        if (-not (Test-Path -LiteralPath $artifact -PathType Leaf)) { throw "$($r.evidence_id): the artifact is missing." }
        if ("sha256:$((Get-FileHash -LiteralPath $artifact -Algorithm SHA256).Hash)" -ne $r.integrity_hash) { throw "$($r.evidence_id): the artifact doesn't match its hash." }
        if ($r.sensitivity -eq 'controlled' -and -not $AllowControlled) { throw "$($r.evidence_id): marked controlled. Use -AllowControlled only if the destination is approved for it." }
        if ($r.data_origin -ne 'observed' -and -not $AllowSimulated) { throw "$($r.evidence_id): the data is $($r.data_origin), not observed. Use -AllowSimulated only for a test." }
        $time = Get-UtcTime $r.collection_time_utc
        [pscustomobject]@{
            Time   = $time
            Record = [pscustomobject][ordered]@{
                TimeGenerated   = $time.ToString('yyyy-MM-ddTHH:mm:ssZ')
                record_id       = 'sha256:' + (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
                evidence_id     = $r.evidence_id
                test_id         = $r.test_id
                result_status   = $r.result_status
                expected_result = $r.expected_result
                observed_result = $r.observed_result
                workload        = $r.workload
                environment     = $r.environment
                source_context  = $r.source_context
                target          = $r.target
                collector_id    = $r.collector_id
                sensitivity     = $r.sensitivity
                data_origin     = $r.data_origin
                measurements    = $(if ($r.measurements) { $r.measurements } else { [pscustomobject]@{} })
            }
        }
    }
}

function Get-PrtgResult($Rows) {
    # The newest result for each test, client and target, so an old failure doesn't outlive its fix.
    $latest = @($Rows | Group-Object { '{0}|{1}|{2}' -f $_.Record.test_id, $_.Record.source_context, $_.Record.target } |
            ForEach-Object { $_.Group | Sort-Object Time -Descending | Select-Object -First 1 })
    $now = [DateTime]::UtcNow
    $oldest = ($latest | Sort-Object Time | Select-Object -First 1).Time
    if ($oldest -gt $now.AddMinutes(5)) { throw 'A result is dated in the future. Check the clock on the client.' }
    $failed = @($latest | Where-Object { $_.Record.result_status -eq 'Fail' })
    $warned = @($latest | Where-Object { $_.Record.result_status -eq 'Warning' })
    $unsettled = @($latest | Where-Object { $_.Record.result_status -eq 'Inconclusive' })
    $channels = New-Object Collections.ArrayList
    [void]$channels.Add([ordered]@{ channel = 'Failed checks'; value = $failed.Count; unit = 'Count'; limitmode = 1; limitmaxerror = 0 })
    [void]$channels.Add([ordered]@{ channel = 'Checks with a warning'; value = $warned.Count; unit = 'Count'; limitmode = 1; limitmaxwarning = 0 })
    # No limit: TCP-CONNECT is inconclusive by design, so a limit here would never clear.
    [void]$channels.Add([ordered]@{ channel = 'Inconclusive checks'; value = $unsettled.Count; unit = 'Count' })
    [void]$channels.Add([ordered]@{ channel = 'Age of the oldest result'; value = [int][Math]::Max(0, ($now - $oldest).TotalMinutes); unit = 'Custom'; customunit = 'min'; limitmode = 1; limitmaxerror = $MaxAgeMinutes })
    $names = @{}
    foreach ($row in ($latest | Sort-Object { $_.Record.evidence_id })) {
        foreach ($m in $row.Record.measurements.PSObject.Properties) {
            if ($m.Value -isnot [ValueType] -or $m.Value -is [bool] -or $m.Value -is [DateTime]) { continue }
            $name = "$($row.Record.test_id) $($m.Name)"
            if ($names.ContainsKey($name)) { $name = "$name ($($row.Record.evidence_id))" }
            $names[$name] = $true
            $unit = $(if ($m.Name -match '_ms$') { 'ms' } else { 'value' })
            [void]$channels.Add([ordered]@{ channel = $name; value = [double]$m.Value; float = 1; unit = 'Custom'; customunit = $unit })
        }
    }
    if ($channels.Count -gt 50) { throw "PRTG supports 50 channels in a sensor and this case needs $($channels.Count). Use one case for each site." }
    $names = @(@($failed) + @($warned) | ForEach-Object { "$($_.Record.test_id): $($_.Record.result_status)" } | Sort-Object -Unique)
    $text = $(if ($names.Count) { $names -join '; ' } else { "$($latest.Count) checks: none failed or warned" })
    if (@($latest | Where-Object { $_.Record.data_origin -ne 'observed' }).Count) { $text = "NOT REAL DATA (simulated or derived). $text" }
    [ordered]@{ prtg = [ordered]@{ text = Get-PrtgText $text; result = $channels.ToArray() } }
}

function Get-PrtgText([string]$Text) {
    # PRTG cuts a message at a number sign and at 2,000 characters.
    $clean = $Text -replace '#', 'No. '
    $clean.Substring(0, [Math]::Min(2000, $clean.Length))
}

if ($Target -eq 'Prtg') {
    # PRTG shows an error result as a sensor that is down, so a broken run is never mistaken for a healthy path.
    try { Get-PrtgResult @(Read-EdndCase) | ConvertTo-Json -Depth 6 -Compress }
    catch { [ordered]@{ prtg = [ordered]@{ error = 1; text = Get-PrtgText $_.Exception.Message } } | ConvertTo-Json -Compress }
    exit 0
}

$rows = @(Read-EdndCase)
if (-not $Uri) { throw "-Uri is required for $Target." }
$base = [Uri]$Uri
if (-not $base.IsAbsoluteUri -or ($base.Scheme -ne 'https' -and -not ($base.Scheme -eq 'http' -and $base.IsLoopback))) { throw '-Uri must start with https://.' }
if ($Target -eq 'Splunk') {
    $address = "$($Uri.TrimEnd('/'))/services/collector/event"
    $scheme = 'Splunk'
}
else {
    if ($DcrImmutableId -notmatch '^dcr-[A-Za-z0-9]+$') { throw '-DcrImmutableId is required for LogAnalytics and starts with dcr-.' }
    $address = "$($Uri.TrimEnd('/'))/dataCollectionRules/$DcrImmutableId/streams/$([Uri]::EscapeDataString($StreamName))?api-version=2023-01-01"
    $scheme = 'Bearer'
}
$epoch = New-Object DateTime 1970, 1, 1, 0, 0, 0, ([DateTimeKind]::Utc)
$batches = @(for ($i = 0; $i -lt $rows.Count; $i += 100) {
        $part = @($rows[$i..([Math]::Min($i + 99, $rows.Count - 1))])
        if ($Target -eq 'Splunk') {
            ($part | ForEach-Object {
                [ordered]@{ time = [long]($_.Time - $epoch).TotalSeconds; source = 'fmw-ednd'; sourcetype = 'fmw:ednd:evidence'; event = $_.Record } | ConvertTo-Json -Depth 8 -Compress
            }) -join "`n"
        }
        else { ConvertTo-Json -InputObject @($part | ForEach-Object { $_.Record }) -Depth 8 -Compress }
    })
if (-not $Send) {
    "PREVIEW: nothing was sent. $($rows.Count) record(s) would go to $address"
    $batches
    exit 0
}
if (-not $env:EDND_SEND_TOKEN) { throw 'Set the environment variable EDND_SEND_TOKEN before using -Send.' }
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
foreach ($body in $batches) {
    # No redirects: a redirect could hand the token to another host.
    $null = Invoke-RestMethod -Method Post -Uri $address -Headers @{ Authorization = "$scheme $env:EDND_SEND_TOKEN" } -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body)) -MaximumRedirection 0 -TimeoutSec 60
}
"Sent $($rows.Count) record(s) to $address"
