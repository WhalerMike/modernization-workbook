# Chapter 03: is every source on the register still delivering?

function Invoke-SnDelivery {
    <#
    .SYNOPSIS
        Every table on the register against the snapshot: fresh within the shortest MaxSilence of its sources
        (FR), no unexplained drop in volume since the same day last week (VL), and a silence test on record
        that raised an alert (ST). Silence is measured at the snapshot's own time. Writes freshness.csv and
        volume.csv.
    .EXAMPLE
        Invoke-SnDelivery -Settings $s -SnapshotPath out/snapshot -OutputPath out/delivery -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $snap = Read-SnSnapshot -Path $SnapshotPath; $taken = Get-SnDate $snap.asOf
    $why = Get-SnExplanation -Settings $Settings -AsOf $AsOf
    $reg = @(Get-SnRegister -Settings $Settings | Where-Object { $_.Table -and $null -ne $_.MaxSilence })
    $rows = [Collections.Generic.List[object]]::new(); $n = 0
    $fresh = @(foreach ($g in ($reg | Group-Object Table | Sort-Object Name)) {
            $n++
            $max = [TimeSpan]::FromTicks([long](@($g.Group | ForEach-Object { $_.MaxSilence.Ticks }) | Measure-Object -Minimum).Minimum)
            $hit = @($snap.freshness.items | Where-Object { $_.TableName -eq $g.Name }) | Select-Object -First 1
            $last = if ($hit) { Get-SnDate $hit.LastEvent } else { $null }
            $quiet = if ($last) { $taken - $last } else { $null }
            $state = if (-not $last) { 'NO DATA IN 7 DAYS' } elseif ($quiet -gt $max) { 'STALE' } else { 'OK' }
            $owner = @($g.Group | ForEach-Object Owner | Sort-Object -Unique) -join ', '
            $detail = switch ($state) {
                'OK' { "quiet for $(Format-SnSpan $quiet); the limit is $(Format-SnSpan $max)" }
                'STALE' { "STALE: quiet for $(Format-SnSpan $quiet); the limit is $(Format-SnSpan $max); tell $owner" }
                default { "NO DATA IN 7 DAYS; tell $owner" }
            }
            $rows.Add((New-SnCheck -Id ('FR-{0:d2}' -f $n) -Status $(if ($state -eq 'OK') { 'Pass' } else { 'Fail' }) -Subject $g.Name -Detail $detail))
            [pscustomobject][ordered]@{ Table = $g.Name; Status = $state; LastEvent = $(if ($last) { ConvertTo-SnUtc $last } else { '' }); MaxSilenceMinutes = [int]$max.TotalMinutes; Owner = $owner }
        })
    $n = 0
    $vol = @(foreach ($v in ($snap.volume.items | Sort-Object { "$($_.DataType)" })) {
            $was = [double](ConvertTo-SnNumber $v.WeekAgoMB); $is = [double](ConvertTo-SnNumber $v.LastDayMB)
            if ($was -le 0) { continue }
            $pct = [Math]::Round(100.0 * ($is - $was) / $was, 1); $t = "$($v.DataType)"
            $reason = if ($why.Contains("volume:$t")) { "$($why["volume:$t"].reason)" } else { '' }
            if ($pct -lt - [double]$Settings.volumeDropPercent) {
                $n++
                $rows.Add((New-SnCheck -Id ('VL-{0:d2}' -f $n) -Status $(if ($reason) { 'Pass' } else { 'Fail' }) -Subject $t -Detail "$(Format-SnNumber $pct '0.#')% against the same day last week$(if ($reason) { ": $reason" } else { '; some senders may have stopped' })"))
            }
            [pscustomobject][ordered]@{ Table = $t; WeekAgoMB = $v.WeekAgoMB; LastDayMB = $v.LastDayMB; ChangePercent = (Format-SnNumber $pct '0.0'); Explanation = $reason }
        })
    if (-not $n) { $rows.Add((New-SnCheck -Id 'VL-00' -Status Pass -Subject 'Volume' -Detail "no table fell more than $($Settings.volumeDropPercent)%")) }
    $tests = @(if (Test-SnInput -Settings $Settings -Name silenceTests) { Read-SnCsv -Path $Settings.inputs.silenceTests | Where-Object { "$($_.table)".Trim() } })
    $ok = @(); $bad = @()
    foreach ($t in $tests) {
        if ("$($t.table)" -notin @($reg | ForEach-Object Table)) { $bad += "$($t.table) isn't on the register" }
        elseif (-not "$($t.alertAt)".Trim()) { $bad += "$($t.table) was stopped on $((ConvertTo-SnUtc $t.stoppedAt).Substring(0, 10)) and no alert came" }
        elseif ((Get-SnDate $t.alertAt) -lt (Get-SnDate $t.stoppedAt)) { $bad += "$($t.table): the alert is dated before the source stopped" }
        elseif (((Get-SnDate $AsOf) - (Get-SnDate $t.stoppedAt)).TotalDays -gt [double]$Settings.silenceTestMaxAgeDays) { $bad += "$($t.table): the test is more than $($Settings.silenceTestMaxAgeDays) days old" }
        else { $ok += "$($t.table) was stopped on $((ConvertTo-SnUtc $t.stoppedAt).Substring(0, 10)) and the alert came after $(Format-SnSpan ((Get-SnDate $t.alertAt) - (Get-SnDate $t.stoppedAt)))" }
    }
    $rows.Add((New-SnCheck -Id 'ST-01' -Status $(if ($ok.Count) { 'Pass' } else { 'Fail' }) -Subject 'Silence test' -Detail $(if ($ok.Count) { $ok -join '; ' } elseif ($bad.Count) { $bad -join '; ' } else { 'no source has been stopped on purpose to see the alert' })))
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'freshness.csv') -Rows $fresh -Columns Table, Status, LastEvent, MaxSilenceMinutes, Owner
    Write-SnCsv -Path (Join-Path $out 'volume.csv') -Rows $vol -Columns Table, WeekAgoMB, LastDayMB, ChangePercent, Explanation
    if ($tests.Count) { Copy-Item -LiteralPath $Settings.inputs.silenceTests -Destination (Join-Path $out 'silence-tests.csv') }
    Complete-SnRun -Task delivery -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
