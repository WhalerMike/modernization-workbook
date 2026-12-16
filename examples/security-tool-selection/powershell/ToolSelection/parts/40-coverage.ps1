# Chapter 04: coverage against the device inventory.

function Get-TsDeviceKey {
    <#
    .SYNOPSIS
        The name two tools can be compared on: the first label of a host name, in lowercase. An IPv4 address
        stays whole.
    .EXAMPLE
        Get-TsDeviceKey 'SRV-01.contoso.example'
    #>
    param([Parameter(Mandatory)][AllowEmptyString()][string]$Name)
    $n = $Name.Trim().ToLowerInvariant()
    if ($n -match '^\d{1,3}(\.\d{1,3}){3}$') { return $n }
    $n.Split('.')[0]
}

function Get-TsCoverage {
    <#
    .SYNOPSIS
        One tool's coverage of an inventory: each device covered, stale (last seen before the cutoff) or
        missing, and the names the inventory doesn't have. Throws when two inventory names shorten to the same
        one.
    .EXAMPLE
        Get-TsCoverage -Inventory $inv -Seen (Read-TsCsv owned-edr.csv) -Cutoff ([datetime]'2026-12-08')
    #>
    param([Parameter(Mandatory)][object[]]$Inventory, [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Seen, [datetime]$Cutoff = [datetime]::MinValue)
    $key = @{}
    foreach ($d in $Inventory) {
        $k = Get-TsDeviceKey "$($d.DeviceName)"
        if (-not $k) { throw 'The inventory has a row with no DeviceName.' }
        if ($key.Contains($k)) { throw "The inventory has '$($key[$k].DeviceName)' and '$($d.DeviceName)', which shorten to the same name. Give one a distinct name in every file before comparing." }
        $key[$k] = $d
    }
    $last = @{}
    foreach ($s in $Seen) {
        $k = Get-TsDeviceKey "$($s.DeviceName)"
        if (-not $k) { continue }
        $when = if ("$(Get-TsV $s 'LastSeen')".Trim()) { Get-TsDate $s.LastSeen } else { [datetime]::MaxValue }
        if (-not $last.Contains($k) -or $when -gt $last[$k]) { $last[$k] = $when }
    }
    $devices = @(foreach ($k in ($key.Keys | Sort-Object)) {
            $state = if (-not $last.Contains($k)) { 'missing' } elseif ($last[$k] -lt $Cutoff) { 'stale' } else { 'covered' }
            [pscustomobject][ordered]@{ Device = $k; Platform = "$($key[$k].Platform)"; State = $state }
        })
    @{ Devices = $devices; NotInInventory = @($last.Keys | Where-Object { -not $key.Contains($_) } | Sort-Object) }
}

function Get-TsPercent {
    <#
    .SYNOPSIS
        A percentage to one decimal, rounded down, so 94.96 never reads as 95.0.
    .EXAMPLE
        Get-TsPercent -Part 7 -Whole 12
    #>
    param([Parameter(Mandatory)][int]$Part, [Parameter(Mandatory)][int]$Whole)
    Format-TsNumber ([math]::Floor(1000 * $Part / $Whole) / 10) '0.0'
}

function Invoke-TsCoverage {
    <#
    .SYNOPSIS
        Compares each shortlisted tool's device export (<candidate id>.csv in inputs.coverage) with the
        inventory, and measures every coverage requirement against its pass mark. A device last seen more than
        maxAgeDays before -AsOf isn't covered. Writes coverage.csv, devices.csv and requirement-results.csv.
        For the full scope after a change, pass -InventoryPath, -CoveragePath and -Tool.
    .EXAMPLE
        Invoke-TsCoverage -Settings $s -OutputPath out/coverage -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf,
        [string]$InventoryPath, [string]$CoveragePath, [string[]]$Tool)
    $inv = @(Read-TsCsv -Path $(if ($InventoryPath) { $InventoryPath } else { Get-TsInput -Settings $Settings -Name inventory }))
    $dir = if ($CoveragePath) { $CoveragePath } else { Get-TsInput -Settings $Settings -Name coverage }
    if (-not $inv.Count) { throw 'The inventory is empty: coverage needs a denominator.' }
    $reqs = @((Get-TsRequirement -Settings $Settings).requirements | Where-Object { $_.kind -eq 'coverage' })
    $why = @(if (Test-TsInput -Settings $Settings -Name explanations) { Read-TsCsv -Path $Settings.inputs.explanations })
    $cut = (Get-TsDate $AsOf).AddDays(-[int]$Settings.maxAgeDays)
    $ids = @(Get-TsCandidate -Settings $Settings | ForEach-Object id)
    if ($Tool) { $ids = @($ids | Where-Object { $_ -in $Tool }) }
    if (-not $ids.Count) { throw 'No shortlisted tool to measure.' }
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new(); $sum = [Collections.Generic.List[object]]::new()
    $dev = [Collections.Generic.List[object]]::new(); $res = [Collections.Generic.List[object]]::new()
    foreach ($id in $ids) {
        $c = Get-TsCoverage -Inventory $inv -Seen @(Read-TsCsv -Path (Join-Path $dir "$id.csv")) -Cutoff $cut
        foreach ($d in $c.Devices) { $dev.Add([pscustomobject][ordered]@{ Tool = $id; Device = $d.Device; Platform = $d.Platform; State = $d.State }) }
        foreach ($p in @('All') + @($c.Devices | ForEach-Object Platform | Sort-Object -Unique)) {
            $set = @($c.Devices | Where-Object { $p -eq 'All' -or $_.Platform -eq $p })
            $got = @($set | Where-Object State -EQ 'covered').Count
            $sum.Add([pscustomobject][ordered]@{ Tool = $id; Platform = $p; Inventory = $set.Count; Covered = $got; Percent = (Get-TsPercent -Part $got -Whole $set.Count) })
        }
        foreach ($q in $reqs) {
            $scope = @((Get-TsV $q 'platforms') | Where-Object { $_ })
            $set = @($c.Devices | Where-Object { -not $scope.Count -or $_.Platform -in $scope })
            if (-not $set.Count) { $rows.Add((New-TsCheck -Id $q.id -Status Fail -Subject $id -Detail "the inventory has no $($scope -join ' or ') device")); continue }
            $got = @($set | Where-Object State -EQ 'covered').Count
            $ok = (100 * $got) -ge ((ConvertTo-TsNumber $q.passMark) * $set.Count)
            $pct = Get-TsPercent -Part $got -Whole $set.Count
            $gap = @($set | Where-Object State -NE 'covered' | ForEach-Object { if ($_.State -eq 'stale') { "$($_.Device) (stale)" } else { $_.Device } })
            $rows.Add((New-TsCheck -Id $q.id -Status $(if ($ok) { 'Pass' } elseif ($q.type -eq 'must') { 'Fail' } else { 'Warn' }) -Subject $id -Detail ("$got of $($set.Count) ($pct%), pass mark $($q.passMark)%" + $(if ($gap.Count) { "; not covered: $($gap -join ', ')" } else { '' }))))
            $res.Add([pscustomobject][ordered]@{ Requirement = $q.id; Type = $q.type; Tool = $id; Result = $(if ($ok) { 'supported' } else { 'missed' }); Detail = "$pct%" })
        }
        $told = @($why | Where-Object { $_.tool -eq $id -and "$($_.explanation)".Trim() } | ForEach-Object { Get-TsDeviceKey "$($_.DeviceName)" })
        $un = @($c.Devices | Where-Object { $_.State -ne 'covered' -and $_.Device -notin $told } | ForEach-Object Device)
        $rows.Add((New-TsCheck -Id 'EXPLAIN' -Status $(if ($un.Count) { 'Warn' } else { 'Pass' }) -Subject $id -Detail $(if ($un.Count) { "no explanation for $($un -join ', ')" } else { 'every device that isn''t covered has an explanation' })))
        if ($c.NotInInventory.Count) { $rows.Add((New-TsCheck -Id 'UNKNOWN' -Status Warn -Subject $id -Detail "not in the inventory: $($c.NotInInventory -join ', '); fix the inventory, it isn't extra coverage")) }
    }
    Write-TsCsv -Path (Join-Path $out 'coverage.csv') -Rows $sum.ToArray() -Columns Tool, Platform, Inventory, Covered, Percent
    Write-TsCsv -Path (Join-Path $out 'devices.csv') -Rows $dev.ToArray() -Columns Tool, Device, Platform, State
    Write-TsCsv -Path (Join-Path $out 'requirement-results.csv') -Rows $res.ToArray() -Columns Requirement, Type, Tool, Result, Detail
    Complete-TsRun -Task coverage -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings
}
