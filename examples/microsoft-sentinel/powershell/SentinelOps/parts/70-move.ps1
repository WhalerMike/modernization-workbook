# Chapter 07: is the workspace ready for, or finished with, the move to the Defender portal?

$script:PortalEnd = '2027-03-31'
$script:ChangedFields = @('IncidentTitle', 'IncidentDescription', 'IncidentProviderName')
$script:TestSteps = @('event', 'alert', 'incident', 'automation', 'ticket', 'closed')

function Invoke-SnMove {
    <#
    .SYNOPSIS
        The move to the Defender portal: the days left (MV), what can stop or surprise it (PR), every automation
        rule that depends on a field the move changes (AU), who makes the incidents after the move (IN), the
        start-to-finish test (EE), and every runbook that still links to the Azure portal (RB). Writes
        automation.csv and runbook-links.csv.
    .EXAMPLE
        Invoke-SnMove -Settings $s -SnapshotPath out/snapshot -OutputPath out/move -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $snap = Read-SnSnapshot -Path $SnapshotPath; $m = Read-SnJson -Path (Get-SnInput -Settings $Settings -Name move)
    $rows = [Collections.Generic.List[object]]::new()
    $add = { param($Id, $Status, $Subject, $Detail) $rows.Add((New-SnCheck -Id $Id -Status $Status -Subject $Subject -Detail $Detail)) }
    $on = "$(Get-SnV $m 'productionConnectedOn')"; $moved = -not (Test-SnPlaceholder $on)
    $days = [int]((Get-SnDate $script:PortalEnd).Date - (Get-SnDate $AsOf).Date).TotalDays
    & $add 'MV-01' $(if ($moved) { 'Pass' } elseif ($days -lt 0) { 'Fail' } else { 'Warn' }) 'Production' $(if ($moved) { "connected to the Defender portal on $((ConvertTo-SnUtc $on).Substring(0, 10))" } elseif ($days -lt 0) { "not connected, and support in the Azure portal ended $(-$days) days ago" } else { "not connected; $days days until support in the Azure portal ends" })

    $p = Get-SnV @($snap.workspace.items)[0] 'properties'; $private = "$(Get-SnV $p 'publicNetworkAccessForQuery')" -eq 'Disabled'
    & $add 'PR-01' $(if ($private) { 'Fail' } else { 'Pass' }) 'Private-only queries' $(if ($private) { 'on: the Defender portal can''t read this workspace''s data' } else { 'off' })
    $cmk = [bool](Get-SnV (Get-SnV (@($snap.onboarding.items) | Select-Object -First 1) 'properties') 'customerManagedKey')
    $reviewed = Get-SnV $m 'reviewed'; $i = 1
    foreach ($q in @(
            @('customerManagedKey', 'Customer-managed key', $cmk, 'alerts and incidents won''t use the agency''s key'),
            @('identityInfoPermissions', 'Table permissions on IdentityInfo', $true, 'they stop working in the Defender portal'),
            @('primaryWorkspace', 'Primary workspace', $true, 'only its alerts are correlated with Defender''s'),
            @('dataHandling', 'Data handling terms', $true, 'Defender XDR''s data policies apply'))) {
        $i++; $by = "$(Get-SnV $reviewed $q[0])"; $done = -not (Test-SnPlaceholder $by)
        & $add ('PR-{0:d2}' -f $i) $(if (-not $q[2] -or $done) { 'Pass' } else { 'Fail' }) $q[1] $(if (-not $q[2]) { 'not in use' } elseif ($done) { $by } else { "not reviewed: $($q[3])" })
    }
    $tested = @(Get-SnV $m 'automationTested' | Where-Object { $_ }); $n = 0
    $auto = @(foreach ($r in ($snap.automation.items | Sort-Object { [int](Get-SnV $_.properties 'order') }, { "$(Get-SnV $_.properties 'displayName')" })) {
            $n++; $t = "$(Get-SnV $r.properties 'displayName')"; $json = ConvertTo-Json -InputObject $r.properties -Depth 30
            # Matches the whole quoted value, so a rule named "IncidentTitle cleanup" isn't a hit.
            $uses = @($script:ChangedFields | Where-Object { $json -match "`"$_`"" })
            $rec = @($tested | Where-Object { "$(Get-SnV $_ 'rule')" -eq $t }) | Select-Object -First 1
            $record = "$(Get-SnV $rec 'record')"; $ok = -not $uses.Count -or -not (Test-SnPlaceholder $record)
            & $add ('AU-{0:d2}' -f $n) $(if ($ok) { 'Pass' } else { 'Fail' }) $t $(if (-not $uses.Count) { 'uses no field the move changes' } elseif ($ok) { "uses $($uses -join ', '); tested in $record" } else { "uses $($uses -join ', '), which the move changes" })
            [pscustomobject][ordered]@{ Rule = $t; Uses = $uses; Record = $record }
        })
    if ($moved) {
        $other = @($snap.incidents.items | Where-Object { "$($_.ProviderName)" -ne 'Microsoft XDR' -and (Get-SnDate $_.Last) -ge (Get-SnDate $on).AddDays(1) })
        $xdr = @($snap.incidents.items | Where-Object { "$($_.ProviderName)" -eq 'Microsoft XDR' })
        & $add 'IN-01' $(if ($other.Count -or -not $xdr.Count) { 'Fail' } else { 'Pass' }) 'Incident provider' $(if ($other.Count) { "still making incidents since the move: $(@($other | ForEach-Object ProviderName) -join ', ')" } elseif ($xdr.Count) { "Microsoft XDR made $($xdr[0].Incidents) incident(s) in the last week" } else { 'no incident from Microsoft XDR in the last week' })
    } else { & $add 'IN-01' 'Info' 'Incident provider' 'checked once production is connected' }
    $e = Get-SnV $m 'endToEndTest'
    $gap = @($script:TestSteps | Where-Object { Test-SnPlaceholder "$(Get-SnV $e $_)" })
    $times = @(if (-not $gap.Count) { $script:TestSteps | ForEach-Object { Get-SnDate (Get-SnV $e $_) } })
    $back = @(for ($k = 1; $k -lt $times.Count; $k++) { if ($times[$k] -lt $times[$k - 1]) { $script:TestSteps[$k] } })
    $early = $moved -and $times.Count -and $times[0] -lt (Get-SnDate $on)
    & $add 'EE-01' $(if ($gap.Count -or $back.Count -or $early) { 'Fail' } else { 'Pass' }) 'Start-to-finish test' $(if ($gap.Count) { "no time recorded for: $($gap -join ', ')" } elseif ($back.Count) { "out of order: $($back -join ', ')" } elseif ($early) { 'run before production was connected; run it again' } else { "from event to closure in $(Format-SnSpan ($times[-1] - $times[0]))" })
    $links = @()
    if (Test-SnInput -Settings $Settings -Name runbooks) {
        $dir = (Resolve-Path -LiteralPath $Settings.inputs.runbooks).Path
        $files = @(Get-ChildItem -LiteralPath $dir -Recurse -File | Where-Object { $_.Extension -in '.md', '.txt', '.html', '.csv', '.json' } | Sort-Object FullName)
        $links = @(foreach ($f in $files) {
                $ln = 0
                foreach ($l in [IO.File]::ReadAllLines($f.FullName)) { $ln++; if ($l -match 'portal\.azure\.com') { [pscustomobject][ordered]@{ File = $f.FullName.Substring($dir.Length + 1).Replace('\', '/'); Line = $ln } } }
            })
        & $add 'RB-01' $(if ($links.Count) { 'Fail' } else { 'Pass' }) 'Runbooks' $(if ($links.Count) { "still link to the Azure portal: $(@($links | ForEach-Object { "$($_.File) line $($_.Line)" }) -join '; ')" } else { "$($files.Count) file(s), none links to the Azure portal" })
    } else { & $add 'RB-01' 'Fail' 'Runbooks' 'the settings name no runbooks folder to search' }
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'automation.csv') -Rows $auto -Columns Rule, Uses, Record
    Write-SnCsv -Path (Join-Path $out 'runbook-links.csv') -Rows $links -Columns File, Line
    Copy-Item -LiteralPath $Settings.inputs.move -Destination (Join-Path $out 'move.json')
    Complete-SnRun -Task move -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
