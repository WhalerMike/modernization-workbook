#Requires -Version 5.1
<#
.SYNOPSIS
    Reads HTTP Server test results from ThousandEyes and records, for each agent, who issued the certificate it saw.
.DESCRIPTION
    Read-only. It sends GET requests to one test's results, or reads JSON files you exported, and writes one
    TLS-ISSUER evidence record for each agent, in the kit's format. An issuer that isn't in the profile's issuer_names
    means something re-signed TLS on that agent's path, or that the list needs updating.
    The API token comes from the environment variable EDND_TE_TOKEN, never from a parameter.
    It writes nothing unless every result can be read, and never overwrites evidence.
.EXAMPLE
    .\Get-ThousandEyesEvidence.ps1 -CasePath out\te -TargetHost outlook.office.com -InputPath export.json
.EXAMPLE
    .\Get-ThousandEyesEvidence.ps1 -CasePath out\te -TargetHost outlook.office.com -ApiBase https://api.thousandeyes.us/v7 -TestId <test-id> -Window 12h
#>
[CmdletBinding(DefaultParameterSetName = 'File')]
param(
    [Parameter(Mandatory)][string]$CasePath,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$')][string]$TargetHost,
    [Parameter(Mandatory, ParameterSetName = 'File')][string[]]$InputPath,
    [Parameter(Mandatory, ParameterSetName = 'Api')][string]$ApiBase,
    [Parameter(Mandatory, ParameterSetName = 'Api')][ValidatePattern('^\d+$')][string]$TestId,
    [Parameter(ParameterSetName = 'Api')][ValidatePattern('^\d+[smhdw]$')][string]$Window = '12h',
    [Parameter(ParameterSetName = 'Api')][ValidatePattern('^\d+$')][string]$AccountGroupId,
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]*$')][string]$Label = 'thousandeyes',
    [string]$ProfilePath,
    [ValidateSet('lab', 'test', 'production')][string]$Environment = 'test',
    [ValidateSet('observed', 'simulated')][string]$DataOrigin = 'observed',
    [ValidateSet('public', 'internal', 'controlled')][string]$Sensitivity = 'internal'
)
$ErrorActionPreference = 'Stop'
$ReaderVersion = '0.1.0'
$MaxPages = 100
$Utf8 = New-Object Text.UTF8Encoding $false
# Windows PowerShell 5.1 leaves $PSScriptRoot empty in a param block's defaults under -File, so the default is set here.
if (-not $ProfilePath) { $ProfilePath = Join-Path $PSScriptRoot 'config/profile.m365-copilot.json' }

function Get-ApiPage {
    $base = [Uri]$ApiBase.TrimEnd('/')
    $known = $base.IsAbsoluteUri -and $base.Scheme -eq 'https' -and $base.Host -in 'api.thousandeyes.us', 'api.thousandeyes.com'
    $local = $base.IsAbsoluteUri -and $base.Scheme -eq 'http' -and $base.IsLoopback
    if (-not $known -and -not $local) { throw '-ApiBase must be https://api.thousandeyes.us/v7 (government) or https://api.thousandeyes.com/v7 (commercial).' }
    if (-not $env:EDND_TE_TOKEN) { throw 'Set the environment variable EDND_TE_TOKEN to a read-only API token.' }
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    $next = "$($base.AbsoluteUri.TrimEnd('/'))/test-results/$TestId/http-server?expand=certificate&window=$Window"
    if ($AccountGroupId) { $next += "&aid=$AccountGroupId" }
    $seen = @{}
    while ($next) {
        $address = [Uri]$next
        # The token goes only to the server you named, whatever a result's link says.
        if (-not $address.IsAbsoluteUri -or $address.GetLeftPart('Authority') -ne $base.GetLeftPart('Authority')) { throw 'A next-page link points to another server. Nothing was written.' }
        if ($seen.ContainsKey($next)) { throw 'The next-page links repeat. Nothing was written.' }
        if ($seen.Count -ge $MaxPages) { throw "More than $MaxPages pages of results. Use a shorter -Window. Nothing was written." }
        $seen[$next] = $true
        $reply = Invoke-WebRequest -UseBasicParsing -Method Get -Uri $address -Headers @{ Authorization = "Bearer $env:EDND_TE_TOKEN"; Accept = 'application/json' } -MaximumRedirection 0 -TimeoutSec 60
        $text = $Utf8.GetString($reply.RawContentStream.ToArray())
        $text
        $page = $text | ConvertFrom-Json
        $next = $(if ($page._links -and $page._links.next) { [string]$page._links.next.href } else { $null })
    }
}

function Get-UtcTime($Value) {
    # PowerShell 7 turns the time into a DateTime while reading JSON; Windows PowerShell 5.1 leaves text.
    if ($Value -is [DateTime]) { return $Value.ToUniversalTime() }
    [DateTime]::Parse($Value, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]'AssumeUniversal, AdjustToUniversal')
}

function Test-CoversHost($Certificate) {
    foreach ($name in @(@($Certificate.subjectAlternativeNames) + @($Certificate.subjectName) | Where-Object { $_ })) {
        if ($name -eq $TargetHost) { return $true }
        # A wildcard covers one label: *.office.com covers outlook.office.com, not a.b.office.com.
        if ($name.StartsWith('*.') -and $TargetHost.Contains('.') -and $TargetHost.Substring($TargetHost.IndexOf('.')) -eq $name.Substring(1)) { return $true }
    }
    $false
}

$profileData = [IO.File]::ReadAllText((Resolve-Path -LiteralPath $ProfilePath).ProviderPath) | ConvertFrom-Json
$expected = @($profileData.issuer_names | Where-Object { $_ })
if (-not $expected.Count) { throw 'The profile has no issuer_names.' }

if ($PSCmdlet.ParameterSetName -eq 'Api') { $pages = @(Get-ApiPage) }
else { $pages = @($InputPath | ForEach-Object { [IO.File]::ReadAllText((Resolve-Path -LiteralPath $_).ProviderPath) }) }

$rounds = @(foreach ($text in $pages) {
        $page = $text | ConvertFrom-Json
        if ($page.PSObject.Properties.Name -notcontains 'results') { throw "This isn't an HTTP Server test result: it has no 'results'. Nothing was written." }
        foreach ($r in @($page.results | Where-Object { $_ })) {
            if (-not $r.agent -or -not $r.agent.agentId -or -not $r.date) { throw 'A result has no agent or no date. Nothing was written.' }
            # The documentation doesn't give the certificates' order, so the server's own is the one that names the host.
            $issuers = @(@($r.sslCertificates) | Where-Object { $_ -and (Test-CoversHost $_) } | ForEach-Object { [string]$_.issuerName } | Where-Object { $_ } | Sort-Object -Unique)
            [pscustomobject]@{
                AgentId   = [string]$r.agent.agentId
                AgentName = [string]$r.agent.agentName
                Time      = Get-UtcTime $r.date
                ServerIp  = [string]$r.serverIp
                Issuer    = $(if ($issuers.Count -eq 1) { $issuers[0] } else { $null })
                HasCerts  = [bool]@($r.sslCertificates | Where-Object { $_ }).Count
                Untrusted = [bool]@($r.sslCertificates | Where-Object { $_ -and $_.hasValidSigningCert -eq $false }).Count
                TlsTime   = $r.sslTime
                Problem   = $(if ($r.errorType -and $r.errorType -ne 'None') { "$($r.errorType): $($r.errorDetails)".TrimEnd(': ') } else { $null })
            }
        }
    })
if (-not $rounds.Count) { throw 'The results are empty. Check the test ID and the time window. Nothing was written.' }

$artifactName = "$Label-http-server.json"
$artifactPath = Join-Path (Join-Path $CasePath 'artifacts') $artifactName
$artifact = $Utf8.GetBytes('{"pages":[' + ($pages -join ',') + ']}' + "`n")
$sha = [Security.Cryptography.SHA256]::Create()
$hash = 'sha256:' + ([BitConverter]::ToString($sha.ComputeHash($artifact)) -replace '-', '').ToLowerInvariant()

$records = @(foreach ($group in ($rounds | Group-Object AgentId | Sort-Object Name)) {
        $all = @($group.Group)
        $newest = $all | Sort-Object Time -Descending | Select-Object -First 1
        $read = @($all | Where-Object { $_.Issuer })
        $wrong = @($read | Where-Object { $_.Issuer -cnotin $expected })
        $issuers = @($read | ForEach-Object { $_.Issuer } | Sort-Object -Unique)
        $untrusted = @($all | Where-Object { $_.Untrusted })
        if ($wrong.Count) { $status = 'Fail' }
        elseif (-not $read.Count) { $status = 'Inconclusive' }
        elseif ($untrusted.Count -or $read.Count -lt $all.Count) { $status = 'Warning' }
        else { $status = 'Pass' }
        if ($read.Count) {
            $observed = "Issuer: $($issuers -join ', '); read in $($read.Count) of $($all.Count) rounds"
            if ($wrong.Count) { $observed += "; not on the list in $($wrong.Count)" }
        }
        elseif (@($all | Where-Object { $_.HasCerts }).Count) { $observed = "No single certificate names $TargetHost in $($all.Count) rounds" }
        else { $observed = "No certificate in $($all.Count) rounds" }
        if ($untrusted.Count) { $observed += "; no valid signing certificate in $($untrusted.Count)" }
        $problems = @($all | Where-Object { $_.Problem } | ForEach-Object { $_.Problem } | Sort-Object -Unique | Select-Object -First 3)
        if ($problems.Count) { $observed += "; errors: $($problems -join '; ')" }
        $tls = @($all | Where-Object { $_.TlsTime -is [ValueType] } | ForEach-Object { [double]$_.TlsTime } | Sort-Object)
        $numbers = [ordered]@{ issuers = $issuers; rounds = $all.Count; rounds_read = $read.Count; rounds_not_on_list = $wrong.Count }
        if ($tls.Count) { $numbers['tls_median_ms'] = ($tls[[int][Math]::Floor(($tls.Count - 1) / 2)] + $tls[[int][Math]::Floor($tls.Count / 2)]) / 2 }
        [ordered]@{
            evidence_id             = "EV-$Label-$($group.Name -replace '[^A-Za-z0-9._-]', '-')-TLS-ISSUER"
            collection_time_utc     = $newest.Time.ToString('yyyy-MM-ddTHH:mm:ssZ')
            collector_id            = 'cisco-thousandeyes'
            collector_version       = "API v7, read by Get-ThousandEyesEvidence.ps1 $ReaderVersion"
            workload                = $profileData.workload
            environment             = $Environment
            source_context          = "ThousandEyes agent $($newest.AgentName) ($($group.Name))"
            target                  = $(if ($newest.ServerIp) { "$TargetHost ($($newest.ServerIp))" } else { $TargetHost })
            test_id                 = 'TLS-ISSUER'
            expected_result         = 'Certificate issued by an authority in the profile''s issuer_names'
            observed_result         = $observed
            result_status           = $status
            authoritative_reference = $profileData.inspection_reference
            artifact_reference      = "artifacts/$artifactName"
            integrity_hash          = $hash
            sensitivity             = $Sensitivity
            limitations             = @(
                'Shows the agent''s path. It matches a user''s path only if the agent uses the same network, proxy and PAC file.',
                'The issuer list is kept by hand: an authority Microsoft adds also fails until it''s listed.',
                'Compares names, as ThousandEyes reports them. It doesn''t check the certificate''s signature.',
                'Shows whether TLS was re-signed, not which device did it.')
            data_origin             = $DataOrigin
            measurements            = $numbers
        }
    })

$folder = Join-Path $CasePath 'evidence'
$paths = @($records | ForEach-Object { Join-Path $folder "$($_.evidence_id).json" })
foreach ($path in @($artifactPath) + $paths) {
    if (Test-Path -LiteralPath $path) { throw "$path exists; evidence is never overwritten. Use another -Label." }
}
$null = New-Item -ItemType Directory -Force -Path (Split-Path -Parent $artifactPath), $folder
[IO.File]::WriteAllBytes($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($artifactPath), $artifact)
for ($i = 0; $i -lt $records.Count; $i++) {
    [IO.File]::WriteAllText($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($paths[$i]), ($records[$i] | ConvertTo-Json -Depth 6) + "`n", $Utf8)
    '{0,-13}{1,-40}{2}' -f $records[$i].result_status, $records[$i].source_context, $records[$i].observed_result
}
