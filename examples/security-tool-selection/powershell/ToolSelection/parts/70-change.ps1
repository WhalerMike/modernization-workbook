# Chapter 07: the change and the retirement.

function Get-TsUnwatchedDay {
    <#
    .SYNOPSIS
        Every date in the change on which neither tool reported a device: one row per date and device.
    .EXAMPLE
        Get-TsUnwatchedDay -Inventory $inv -Reporting $rep -Tool current-edr, owned-edr -Start 2027-01-11 -End 2027-01-15
    #>
    param([Parameter(Mandatory)][object[]]$Inventory, [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Reporting, [Parameter(Mandatory)][string[]]$Tool,
        [Parameter(Mandatory)][string]$Start, [Parameter(Mandatory)][string]$End)
    $iso = { param($d) $d.ToString('yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture) }
    $from = (Get-TsDate $Start).Date; $to = (Get-TsDate $End).Date
    if ($to -lt $from) { throw "The change ends ($End) before it starts ($Start)." }
    $seen = @{}
    foreach ($r in $Reporting) { if ($r.tool -in $Tool) { $seen["$(& $iso (Get-TsDate $r.date))|$(Get-TsDeviceKey $r.DeviceName)"] = $true } }
    $names = @($Inventory | ForEach-Object { Get-TsDeviceKey $_.DeviceName } | Sort-Object -Unique)
    for ($d = $from; $d -le $to; $d = $d.AddDays(1)) {
        $day = & $iso $d
        foreach ($n in $names) { if (-not $seen.Contains("$day|$n")) { [pscustomobject][ordered]@{ Date = $day; Device = $n } } }
    }
}

function Invoke-TsChange {
    <#
    .SYNOPSIS
        Checks the move to the chosen tool: no device had a day when neither tool reported (inputs.reporting),
        every old rule was kept, changed or dropped with a reason and the moved ones were tested (inputs.rules),
        and every log that still has to be kept has a home (inputs.logs). Writes monitoring-gaps.csv.
    .EXAMPLE
        Invoke-TsChange -Settings $s -OutputPath out/change -AsOf 2027-02-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $ch = Read-TsJson -Path (Get-TsInput -Settings $Settings -Name change)
    $inv = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name inventory))
    $holes = @(Get-TsUnwatchedDay -Inventory $inv -Reporting @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name reporting)) -Tool $ch.from, $ch.to -Start $ch.start -End $ch.end)
    $rules = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name rules))
    $logs = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name logs))
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new()
    $who = @($holes | Group-Object Device | Sort-Object Name | ForEach-Object { "$($_.Name) ($($_.Count) day(s), first $($_.Group[0].Date))" })
    $rows.Add((New-TsCheck -Id 'CHG-01' -Status $(if ($who.Count) { 'Fail' } else { 'Pass' }) -Subject 'No unwatched day' -Detail $(if ($who.Count) { "neither tool reported: $($who -join ', ')" } else { "$($inv.Count) device(s), $($ch.start) to $($ch.end)" })))
    $bad = @(foreach ($r in $rules) {
            if ($r.decision -notin 'keep', 'change', 'drop') { "$($r.rule): no decision" }
            elseif ($r.decision -eq 'drop' -and -not "$($r.reason)".Trim()) { "$($r.rule): dropped with no reason" }
            elseif ($r.decision -ne 'drop' -and -not "$($r.testedOn)".Trim()) { "$($r.rule): not tested in the new tool" }
        })
    if (-not $rules.Count) { $bad = @('no rules listed') }
    $moved = @($rules | Where-Object { $_.decision -in 'keep', 'change' }).Count
    $rows.Add((New-TsCheck -Id 'CHG-02' -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject 'Detections moved' -Detail $(if ($bad.Count) { $bad -join '; ' } else { "$moved moved and tested, $($rules.Count - $moved) dropped with a reason" })))
    $bad = @($logs | Where-Object { (Get-TsDate $_.keepUntil) -gt (Get-TsDate $ch.end) -and -not "$($_.home)".Trim() } | ForEach-Object { "$($_.log), kept until $($_.keepUntil)" })
    $rows.Add((New-TsCheck -Id 'CHG-03' -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject 'Old logs have a home' -Detail $(if ($bad.Count) { "no home after the change: $($bad -join '; ')" } else { "$($logs.Count) log set(s) checked" })))
    Write-TsCsv -Path (Join-Path $out 'monitoring-gaps.csv') -Rows $holes -Columns Date, Device
    Complete-TsRun -Task change -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings
}

function Invoke-TsRetirement {
    <#
    .SYNOPSIS
        Checks that the old tool is gone: the software query found it before the retirement and finds nothing
        now (inputs.softwareBefore, inputs.softwareAfter), and every leftover in the retirement list (agent,
        exclusion, account, key, firewall, connector, data, contract) is done with evidence.
    .EXAMPLE
        Invoke-TsRetirement -Settings $s -OutputPath out/retirement -AsOf 2027-02-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $vendor = "$((Read-TsJson -Path (Get-TsInput -Settings $Settings -Name change)).retiredVendor)"
    if (Test-TsPlaceholder $vendor) { throw 'The change file names no retiredVendor.' }
    $word = '(?<!\w)' + [regex]::Escape($vendor) + '(?!\w)'; $seen = @{}
    foreach ($k in 'softwareBefore', 'softwareAfter') {
        $seen[$k] = 0
        foreach ($r in Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name $k)) { if ("$($r.SoftwareVendor)" -match $word) { $seen[$k] += [int]$r.Devices } }
    }
    $items = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name retirement))
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new()
    $gone = $seen.softwareBefore -gt 0 -and $seen.softwareAfter -eq 0
    $rows.Add((New-TsCheck -Id 'RET-01' -Status $(if ($gone) { 'Pass' } else { 'Fail' }) -Subject "$vendor software" -Detail $(if (-not $seen.softwareBefore) { 'the query found nothing before the retirement, so an empty result now proves nothing' } else { "$($seen.softwareBefore) install(s) before, $($seen.softwareAfter) now" })))
    $no = @('agent', 'exclusion', 'account', 'key', 'firewall', 'connector', 'data', 'contract' | Where-Object { $_ -notin @($items | ForEach-Object kind) })
    $rows.Add((New-TsCheck -Id 'RET-02' -Status $(if ($no.Count) { 'Fail' } else { 'Pass' }) -Subject 'Every kind of leftover listed' -Detail $(if ($no.Count) { "no line for $($no -join ', ') (write 'none found' if there is none)" } else { "$($items.Count) item(s)" })))
    $n = 2
    foreach ($i in $items) {
        $n++; $done = [bool]"$($i.doneOn)".Trim(); $proof = [bool]"$($i.evidence)".Trim()
        $rows.Add((New-TsCheck -Id ('RET-{0:d2}' -f $n) -Status $(if ($done -and $proof) { 'Pass' } else { 'Fail' }) -Subject "$($i.kind): $($i.item)" -Detail $(if (-not $done) { 'still there' } elseif (-not $proof) { "marked done $($i.doneOn) with no evidence" } else { "done $($i.doneOn); $($i.evidence)" })))
    }
    Complete-TsRun -Task retirement -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings
}
