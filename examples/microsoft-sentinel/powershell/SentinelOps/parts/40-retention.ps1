# Chapter 04: does every table keep what the register asks for, in a tier a rule can read?

function Invoke-SnRetention {
    <#
    .SYNOPSIS
        Every table on the register against the workspace's table settings: there, on the Analytics plan when a
        rule reads it, searchable and retrievable for at least the register's days (RT); and every table marked
        as evidence copied out by an enabled data export rule (XP). Writes retention.csv.
    .EXAMPLE
        Invoke-SnRetention -Settings $s -SnapshotPath out/snapshot -OutputPath out/retention -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $snap = Read-SnSnapshot -Path $SnapshotPath
    $reg = @(Get-SnRegister -Settings $Settings | Where-Object Table)
    $rows = [Collections.Generic.List[object]]::new(); $n = 0
    $rep = @(foreach ($g in ($reg | Group-Object Table | Sort-Object Name)) {
            $n++
            $a = (@($g.Group | ForEach-Object AnalyticsDays) | Measure-Object -Maximum).Maximum
            $t = (@($g.Group | ForEach-Object TotalDays) | Measure-Object -Maximum).Maximum
            $read = @($g.Group | ForEach-Object { $_.Rules } | Sort-Object -Unique)
            $w = @($snap.tables.items | Where-Object { $_.name -eq $g.Name }) | Select-Object -First 1
            $p = if ($w) { $w.properties } else { $null }
            $plan = "$(Get-SnV $p 'plan')"; $hasA = "$(Get-SnV $p 'retentionInDays')"; $hasT = "$(Get-SnV $p 'totalRetentionInDays')"
            $bad = @()
            if (-not $w) { $bad += 'not in the workspace' }
            else {
                if ($plan -ne 'Analytics' -and $read.Count) { $bad += "on the $plan plan, so $($read -join ', ') can't read it" }
                if ([double]$hasA -lt $a) { $bad += "searchable for $hasA days, not $a" }
                if ([double]$hasT -lt $t) { $bad += "retrievable for $hasT days, not $t" }
            }
            $rows.Add((New-SnCheck -Id ('RT-{0:d2}' -f $n) -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject $g.Name -Detail $(if ($bad.Count) { $bad -join '; ' } else { "$plan, $hasA and $hasT days" })))
            [pscustomobject][ordered]@{ Table = $g.Name; Plan = $plan; AnalyticsDays = $hasA; TotalDays = $hasT; RegisterAnalytics = $a; RegisterTotal = $t; Rules = $read; Result = $(if ($bad.Count) { $bad -join '; ' } else { 'OK' }) }
        })
    $live = @($snap.exports.items | Where-Object { Get-SnV $_.properties 'enable' })
    $copied = @($live | ForEach-Object { Get-SnV $_.properties 'tableNames' } | Sort-Object -Unique)
    $want = @($reg | Where-Object Evidence | ForEach-Object Table | Sort-Object -Unique)
    $miss = @($want | Where-Object { $_ -notin $copied })
    $rows.Add((New-SnCheck -Id 'XP-01' -Status $(if (-not $want.Count) { 'Warn' } elseif ($miss.Count) { 'Fail' } else { 'Pass' }) -Subject 'Evidence copy' -Detail $(if (-not $want.Count) { 'no table on the register is marked as evidence' } elseif ($miss.Count) { "no enabled export rule copies $($miss -join ', ')" } else { "$($want -join ', ') exported; check the storage account's immutability policy by hand" })))
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'retention.csv') -Rows $rep -Columns Table, Plan, AnalyticsDays, TotalDays, RegisterAnalytics, RegisterTotal, Rules, Result
    Complete-SnRun -Task retention -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
