# Chapter 05: test results, effort and cost.

$script:CostItems = @('license', 'ingestion', 'servers', 'training', 'staff', 'exit')

function Get-TsAmount {
    <#
    .SYNOPSIS
        A number of zero or more from a CSV value; throws with the file's name when it isn't one.
    .EXAMPLE
        Get-TsAmount -Value '12.5' -Where 'hours.csv'
    #>
    param([AllowNull()][AllowEmptyString()]$Value, [Parameter(Mandatory)][string]$Where)
    $n = ConvertTo-TsNumber $Value
    if ($null -eq $n -or $n -lt 0) { throw "${Where}: '$Value' isn't a number of zero or more (write 1250, not 1,250)." }
    $n
}

function Get-TsEffort {
    <#
    .SYNOPSIS
        Analyst hours per tool from the daily log (inputs.hours), and the analysts who never worked a tool.
    .EXAMPLE
        Get-TsEffort -Hours (Read-TsCsv tests/fixtures/case/hours.csv) -Tool owned-edr, current-edr
    #>
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Hours, [Parameter(Mandatory)][string[]]$Tool)
    $people = @($Hours | ForEach-Object analyst | Sort-Object -Unique)
    foreach ($id in $Tool) {
        $h = @($Hours | Where-Object { $_.tool -eq $id }); $total = 0.0
        foreach ($x in $h) { $total += Get-TsAmount -Value $x.hours -Where 'hours.csv' }
        $worked = @($h | ForEach-Object analyst | Sort-Object -Unique)
        [pscustomobject][ordered]@{ Tool = $id; Hours = (Format-TsNumber $total '0.0'); DaysLogged = @($h | ForEach-Object date | Sort-Object -Unique).Count; Analysts = $worked.Count; Absent = @($people | Where-Object { $_ -notin $worked }) }
    }
}

function Get-TsCost {
    <#
    .SYNOPSIS
        Cost per tool and kind of cost over the first -Years years (inputs.costs).
    .EXAMPLE
        Get-TsCost -Costs (Read-TsCsv tests/fixtures/case/costs.csv) -Tool owned-edr -Years 3
    #>
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Costs, [Parameter(Mandatory)][string[]]$Tool, [Parameter(Mandatory)][int]$Years)
    foreach ($id in $Tool) {
        $c = @($Costs | Where-Object { $_.tool -eq $id -and [int]$_.year -ge 1 -and [int]$_.year -le $Years })
        $line = [ordered]@{ Tool = $id }; $total = 0.0
        foreach ($i in $script:CostItems) {
            $sub = 0.0
            foreach ($x in @($c | Where-Object { $_.item -eq $i })) { $sub += Get-TsAmount -Value $x.amount -Where 'costs.csv' }
            $line[$i] = Format-TsNumber $sub '0'; $total += $sub
        }
        $line.Total = Format-TsNumber $total '0'
        [pscustomobject]$line
    }
}

function Invoke-TsPilot {
    <#
    .SYNOPSIS
        Checks the pilot's results against the plan: the antivirus mode of each pilot device, every test's
        latest result for every tool with its raw evidence file, whether each test ran inside an approved
        window, analyst hours, and cost over the same years. Writes detections.csv, effort.csv, cost.csv and
        requirement-results.csv. It adds up and compares; it gives no score.
    .EXAMPLE
        Invoke-TsPilot -Settings $s -OutputPath out/pilot -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $reqs = @((Get-TsRequirement -Settings $Settings).requirements)
    $plan = Read-TsJson -Path (Get-TsInput -Settings $Settings -Name pilot)
    $runs = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name results))
    $raw = Get-TsInput -Settings $Settings -Name rawEvidence
    $ids = @(Get-TsCandidate -Settings $Settings | ForEach-Object id)
    $years = [int]$Settings.costYears
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new(); $det = [Collections.Generic.List[object]]::new(); $res = [Collections.Generic.List[object]]::new()

    if (Test-TsInput -Settings $Settings -Name antivirusMode) {
        $want = @((Get-TsV $plan 'antivirusModes') | Where-Object { $_ })
        $bad = @(Read-TsCsv -Path $Settings.inputs.antivirusMode | Where-Object { $_.AMRunningMode -notin $want } | ForEach-Object { "$($_.DeviceName) is $($_.AMRunningMode)" })
        $rows.Add((New-TsCheck -Id 'AVMODE' -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject 'Defender Antivirus mode' -Detail $(if ($bad.Count) { "$($bad -join '; '); the plan allows $($want -join ' or ')" } else { "every pilot device is $($want -join ' or ')" })))
    }

    foreach ($t in @($plan.tests)) {
        $q = @($reqs | Where-Object { $_.id -eq $t.requirement }) | Select-Object -First 1
        if (-not $q) { throw "Test $($t.id) names requirement '$($t.requirement)', which the record doesn't have." }
        foreach ($id in $ids) {
            $mine = @($runs | Where-Object { $_.test -eq $t.id -and $_.tool -eq $id } | Sort-Object { Get-TsDate $_.ranAt })
            if (-not $mine.Count) {
                $rows.Add((New-TsCheck -Id $t.id -Status Fail -Subject $id -Detail "$($t.name): no result recorded"))
                $det.Add([pscustomobject][ordered]@{ Test = $t.id; Requirement = $q.id; Tool = $id; Runs = 0; Result = 'missed'; Minutes = ''; Evidence = '' })
                continue
            }
            $r = $mine[-1]; $min = ConvertTo-TsNumber $r.minutes
            $ok = switch ("$($q.kind)") {
                'detection' { $r.result -eq 'alert' }
                'timed' { $r.result -eq 'done' -and $null -ne $min -and $min -le (ConvertTo-TsNumber $q.passMark) }
                default { $r.result -eq 'done' }
            }
            $notes = @(); $file = "$($r.evidence)".Trim()
            $has = $file -and (Test-Path -LiteralPath (Join-Path $raw $file) -PathType Leaf)
            if (-not $has) { $notes += $(if ($file) { "evidence file $file not found" } else { 'no evidence file named' }) }
            $outside = @($mine | Where-Object { $w = Get-TsDate $_.ranAt; -not @($plan.windows | Where-Object { $w -ge (Get-TsDate $_.from) -and $w -le (Get-TsDate $_.to) }).Count }).Count
            if ($outside) { $notes += "$outside run(s) outside an approved window" }
            $said = "$($t.name): $($r.result)" + $(if ($null -ne $min) { " in $(Format-TsNumber $min) min" } else { '' }) + $(if ($mine.Count -gt 1) { " (run $($mine.Count); the first was a $($mine[0].result))" } else { '' })
            $st = if (-not $has -or $outside) { 'Fail' } elseif ($ok) { 'Pass' } elseif ($q.type -eq 'must') { 'Fail' } else { 'Warn' }
            $rows.Add((New-TsCheck -Id $t.id -Status $st -Subject $id -Detail ((@($said) + $notes) -join '; ')))
            $det.Add([pscustomobject][ordered]@{ Test = $t.id; Requirement = $q.id; Tool = $id; Runs = $mine.Count; Result = $(if ($ok -and $has) { 'supported' } else { 'missed' }); Minutes = "$($r.minutes)"; Evidence = $file })
        }
    }
    foreach ($q in @($reqs | Where-Object { $_.kind -ne 'coverage' })) {
        foreach ($id in $ids) {
            $d = @($det | Where-Object { $_.Requirement -eq $q.id -and $_.Tool -eq $id })
            $good = @($d | Where-Object Result -EQ 'supported').Count
            $res.Add([pscustomobject][ordered]@{ Requirement = $q.id; Type = $q.type; Tool = $id; Result = $(if ($d.Count -and $good -eq $d.Count) { 'supported' } else { 'missed' }); Detail = $(if ($d.Count) { "$good of $($d.Count) test(s)" } else { 'no test in the plan' }) })
        }
    }

    $effort = @(Get-TsEffort -Hours @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name hours)) -Tool $ids)
    foreach ($e in $effort) {
        $st = if (-not $e.DaysLogged) { 'Fail' } elseif ($e.Absent.Count) { 'Warn' } else { 'Pass' }
        $d = if (-not $e.DaysLogged) { 'no hours logged' } else { "$($e.Hours) h on $($e.DaysLogged) day(s), $($e.Analysts) analyst(s)" + $(if ($e.Absent.Count) { "; $($e.Absent -join ', ') never worked this tool, so the hours aren't comparable" } else { '' }) }
        $rows.Add((New-TsCheck -Id 'EFFORT' -Status $st -Subject $e.Tool -Detail $d))
    }

    $costs = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name costs))
    $cost = @(Get-TsCost -Costs $costs -Tool $ids -Years $years)
    foreach ($l in $cost) {
        $c = @($costs | Where-Object { $_.tool -eq $l.Tool })
        $no = @($script:CostItems | Where-Object { $i = $_; -not @($c | Where-Object { $_.item -eq $i }).Count })
        $gap = @(1..$years | Where-Object { $y = $_; -not @($c | Where-Object { $_.item -eq 'license' -and [int]$_.year -eq $y }).Count })
        $quote = @($c | Where-Object { $_.item -eq 'license' -and [int]$_.year -gt 1 -and $_.basis -notin 'renewal', 'contract' }).Count
        $guess = @($c | Where-Object { $_.item -eq 'ingestion' -and $_.basis -ne 'measured' -and (ConvertTo-TsNumber $_.amount) -gt 0 }).Count
        $bad = @(); $warn = @()
        if ($no.Count) { $bad += "no line for $($no -join ', ') (enter 0 if there is none)" }
        if ($gap.Count) { $bad += "no license cost for year $($gap -join ', ')" }
        if ($quote) { $bad += 'later years use the first-year quote, not the renewal price' }
        if ($guess) { $warn += 'ingestion is an estimate, not the measured volume' }
        $total = Format-TsNumber (ConvertTo-TsNumber $l.Total) '#,0'
        $rows.Add((New-TsCheck -Id 'COST' -Status $(if ($bad.Count) { 'Fail' } elseif ($warn.Count) { 'Warn' } else { 'Pass' }) -Subject $l.Tool -Detail ((@("$total over $years year(s)") + $bad + $warn) -join '; ')))
    }
    Write-TsCsv -Path (Join-Path $out 'detections.csv') -Rows $det.ToArray() -Columns Test, Requirement, Tool, Runs, Result, Minutes, Evidence
    Write-TsCsv -Path (Join-Path $out 'effort.csv') -Rows $effort -Columns Tool, Hours, DaysLogged, Analysts
    Write-TsCsv -Path (Join-Path $out 'cost.csv') -Rows $cost -Columns (@('Tool') + $script:CostItems + @('Total'))
    Write-TsCsv -Path (Join-Path $out 'requirement-results.csv') -Rows $res.ToArray() -Columns Requirement, Type, Tool, Result, Detail
    Complete-TsRun -Task pilot -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings
}
