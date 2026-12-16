# Chapter 06: how much billable data arrives, and whether a saving blinded a rule.

function Invoke-SnCost {
    <#
    .SYNOPSIS
        The billable volume of the last 31 full days: each of the five largest tables read by a rule or kept
        for a written reason (BV), the total against the budget in GB (BG), and each reduction on record with
        a change number, the detection engineer's agreement, and a test since the cut in which every rule that
        reads the table fired (CT). Counts gigabytes, not dollars. Writes volume.csv.
    .EXAMPLE
        Invoke-SnCost -Settings $s -SnapshotPath out/snapshot -OutputPath out/cost -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $snap = Read-SnSnapshot -Path $SnapshotPath; $reg = @(Get-SnRegister -Settings $Settings); $why = Get-SnExplanation -Settings $Settings -AsOf $AsOf
    $vol = @($snap.usage.items | ForEach-Object {
            $t = "$($_.DataType)"
            [pscustomobject][ordered]@{ Table = $t; BillableGB = [double](ConvertTo-SnNumber $_.BillableGB); Share = ''; Rules = @($reg | Where-Object Table -EQ $t | ForEach-Object { $_.Rules } | Sort-Object -Unique); OnRegister = ($t -in @($reg | ForEach-Object Table)) }
        } | Where-Object BillableGB -GT 0 | Sort-Object @{ e = 'BillableGB'; Descending = $true }, Table)
    $total = [double](@($vol | ForEach-Object BillableGB) | Measure-Object -Sum).Sum
    foreach ($v in $vol) { $v.Share = "$(Format-SnNumber (100 * $v.BillableGB / $total) '0')%" }
    $rows = [Collections.Generic.List[object]]::new(); $n = 0
    foreach ($v in @($vol | Select-Object -First 5)) {
        $n++
        $kept = @(@($v.Table) + @($reg | Where-Object Table -EQ $v.Table | ForEach-Object Source) | Where-Object { $why.Contains($_) } | ForEach-Object { $why[$_].reason })
        $reason = if ($v.Rules.Count) { "read by $($v.Rules -join ', ')" } else { $kept -join '; ' }
        $rows.Add((New-SnCheck -Id ('BV-{0:d2}' -f $n) -Status $(if ($reason) { 'Pass' } else { 'Fail' }) -Subject $v.Table -Detail "$(Format-SnNumber $v.BillableGB '0.0') GB, $($v.Share): $(if ($reason) { $reason } else { 'no rule reads it, and no reason is written' })"))
    }
    $b = [double]$Settings.budgetGB; $gb = Format-SnNumber $total '0.0'
    $rows.Add((New-SnCheck -Id 'BG-01' -Status $(if ($b -le 0 -or $total -gt $b) { 'Fail' } else { 'Pass' }) -Subject 'Budget' -Detail $(if ($b -le 0) { "$gb GB billable in 31 days, and the settings have no budgetGB" } else { "$gb GB billable in 31 days against $(Format-SnNumber $b '0') GB" })))
    $tests = @(if (Test-SnInput -Settings $Settings -Name ruleTests) { Read-SnCsv -Path $Settings.inputs.ruleTests | Where-Object { "$($_.firedOn)".Trim() } })
    $cuts = @(if (Test-SnInput -Settings $Settings -Name cuts) { Read-SnCsv -Path $Settings.inputs.cuts | Where-Object { "$($_.id)".Trim() } })
    foreach ($c in $cuts) {
        $bad = @(); $read = @($reg | Where-Object Table -EQ $c.table | ForEach-Object { $_.Rules } | Sort-Object -Unique)
        if (-not "$($c.change)".Trim()) { $bad += 'no change record' }
        if ($read.Count -and -not "$($c.agreedBy)".Trim()) { $bad += 'the detection engineer hasn''t agreed' }
        $blind = @($read | Where-Object { $id = $_; -not @($tests | Where-Object { $_.rule -eq $id -and (Get-SnDate $_.firedOn) -ge (Get-SnDate $c.madeOn) }).Count })
        if ($blind.Count) { $bad += "not tested since the cut: $($blind -join ', ')" }
        $rows.Add((New-SnCheck -Id $c.id -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject $c.table -Detail $(if ($bad.Count) { "$($c.action): $($bad -join '; ')" } else { "$($c.action): $($c.change)$(if ($read.Count) { '; every rule that reads it has fired since' })" })))
    }
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'volume.csv') -Rows $vol -Columns Table, BillableGB, Share, Rules, OnRegister
    if ($cuts.Count) { Copy-Item -LiteralPath $Settings.inputs.cuts -Destination (Join-Path $out 'cuts.csv') }
    Complete-SnRun -Task cost -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
