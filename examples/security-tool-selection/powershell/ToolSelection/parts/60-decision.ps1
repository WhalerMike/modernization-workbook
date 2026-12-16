# Chapter 06: the gaps and the decision.

function Test-TsGapRecord {
    <#
    .SYNOPSIS
        What is wrong with one gap record: a missing field, an unknown disposition, a review date that has
        passed, or a gap the runs don't show. Empty when the record is complete.
    .EXAMPLE
        Test-TsGapRecord -Gap $gap -Missed @{ 'owned-edr' = @('EDR-3') } -AsOf 2026-12-15
    #>
    param([Parameter(Mandatory)]$Gap, [Parameter(Mandatory)][hashtable]$Missed, [Parameter(Mandatory)][string]$AsOf)
    foreach ($k in 'requirement', 'tool', 'compensatingControl', 'disposition', 'owner', 'approver', 'reviewBy') { if (-not "$(Get-TsV $Gap $k)".Trim()) { "no $k" } }
    if ("$($Gap.disposition)".Trim() -and $Gap.disposition -notin 'specialist', 'accept', 'wait') { "disposition '$($Gap.disposition)' isn't specialist, accept or wait" }
    if ("$($Gap.reviewBy)".Trim() -and (Get-TsDate $Gap.reviewBy) -lt (Get-TsDate $AsOf)) { "review date $($Gap.reviewBy) has passed" }
    if ("$($Gap.tool)".Trim() -and (-not $Missed.Contains("$($Gap.tool)") -or $Gap.requirement -notin $Missed["$($Gap.tool)"])) { "the runs don't show $($Gap.tool) missing $($Gap.requirement)" }
}

function Test-TsDecisionRecord {
    <#
    .SYNOPSIS
        Checks a decision record against the runs: the outcome fits the tools named (DEC-01), every must the
        chosen tools missed has a complete gap record (DEC-02), its numbers are the runs' numbers (DEC-03), and
        it is signed and complete (DEC-04).
    .EXAMPLE
        Test-TsDecisionRecord -Decision $d -Candidates $cands -Missed $missed -Closed $closed -Numbers $numbers -PilotEnd 2026-12-04
    #>
    param([Parameter(Mandatory)][hashtable]$Decision, [Parameter(Mandatory)][object[]]$Candidates, [Parameter(Mandatory)][hashtable]$Missed,
        [Parameter(Mandatory)][hashtable]$Closed, [Parameter(Mandatory)][hashtable]$Numbers, [string]$PilotEnd = '')
    $d = $Decision; $ids = @($Candidates | ForEach-Object id)
    $chosen = @((Get-TsV $d 'tools') | Where-Object { $_ }); $bad = @()
    $want = @{ owned = 1; specialist = 1; both = 2; neither = 0 }; $outcome = "$($d.outcome)"
    if (-not $want.Contains($outcome)) { $bad += "outcome '$outcome' isn't owned, specialist, both or neither" }
    elseif ($chosen.Count -ne $want[$outcome]) { $bad += "'$outcome' names $($want[$outcome]) tool(s), not $($chosen.Count)" }
    foreach ($c in $chosen) { if ($c -notin $ids) { $bad += "$c isn't on the shortlist" } }
    if ($outcome -eq 'owned' -and $chosen.Count -eq 1 -and -not @($Candidates | Where-Object { $_.id -eq $chosen[0] -and $_.role -like 'owned*' }).Count) { $bad += "$($chosen[0]) isn't the owned tool" }
    if ($outcome -eq 'both' -and -not "$(Get-TsV $d 'boundary')".Trim()) { $bad += 'two tools stay and no boundary between them is written' }
    if ($outcome -eq 'neither') { $fine = @($ids | Where-Object { -not $Missed[$_].Count }); if ($fine.Count) { $bad += "$($fine -join ', ') supported every must" } }
    New-TsCheck -Id 'DEC-01' -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject 'Outcome' -Detail $(if ($bad.Count) { $bad -join '; ' } else { "${outcome}: $($chosen -join ' and ')" })

    # With two tools, a must is open only when both miss it.
    $known = @($chosen | Where-Object { $_ -in $ids }); $open = @()
    if ($known.Count) {
        foreach ($q in $Missed[$known[0]]) {
            $other = @($known | Where-Object { $q -notin $Missed[$_] }).Count
            $record = @($known | Where-Object { $Closed.Contains("$_|$q") }).Count
            if (-not $other -and -not $record) { $open += $q }
        }
    }
    New-TsCheck -Id 'DEC-02' -Status $(if ($open.Count) { 'Fail' } else { 'Pass' }) -Subject 'Missed musts have gap records' -Detail $(if ($open.Count) { "no complete gap record for $($open -join ', ')" } else { 'each one has a complete record, or there are none' })

    $diff = @(); $cites = Get-TsV $d 'cites'
    foreach ($what in 'coverage', 'hours', 'cost') {
        foreach ($id in $ids) {
            $a = ConvertTo-TsNumber (Get-TsV (Get-TsV $cites $what) $id); $b = ConvertTo-TsNumber $Numbers[$what][$id]
            if ($null -eq $a) { $diff += "no $what for $id" } elseif ($a -ne $b) { $diff += "$what for ${id}: the record says $(Format-TsNumber $a), the run $(Format-TsNumber $b)" }
        }
    }
    New-TsCheck -Id 'DEC-03' -Status $(if ($diff.Count) { 'Fail' } else { 'Pass' }) -Subject 'Numbers match the runs' -Detail $(if ($diff.Count) { $diff -join '; ' } else { 'coverage, hours and cost' })

    $bad = @(); $sign = Get-TsV $d 'signed'
    foreach ($k in 'ciso', 'on') { if (Test-TsPlaceholder "$(Get-TsV $sign $k)") { $bad += "not signed ($k)" } }
    if (-not $bad.Count -and $PilotEnd -and (Get-TsDate $sign.on) -lt (Get-TsDate $PilotEnd)) { $bad += "signed $($sign.on), before the pilot ended on $PilotEnd" }
    if (Test-TsPlaceholder "$(Get-TsV $d 'bestArgumentForOther')") { $bad += 'no best argument for the other option' }
    if ((Test-TsPlaceholder "$(Get-TsV $d 'overlapRetiresOn')") -and (Test-TsPlaceholder "$(Get-TsV $d 'overlapReason')")) { $bad += 'no overlap retirement date and no reason to stay' }
    if (Test-TsPlaceholder "$(Get-TsV $d 'nextReview')") { $bad += 'no next review date' }
    New-TsCheck -Id 'DEC-04' -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject 'Record complete' -Detail $(if ($bad.Count) { $bad -join '; ' } else { "signed $($sign.on); next review $($d.nextReview)" })
}

function Invoke-TsDecision {
    <#
    .SYNOPSIS
        Puts the coverage and pilot runs' requirement results side by side (matrix.csv), lists every must a tool
        missed, writes the numbers a decision record needs (decision-numbers.md), and checks the agency's gap
        and decision records against them when they exist. It names no winner: the CISO decides.
    .EXAMPLE
        Invoke-TsDecision -Settings $s -CoverageRun out/coverage -PilotRun out/pilot -OutputPath out/decision -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$CoverageRun, [Parameter(Mandatory)][string]$PilotRun, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    foreach ($r in @(@('coverage', $CoverageRun), @('pilot', $PilotRun))) {
        $t = Test-TsRunFolder -Path $r[1]
        if (-not $t.Ok) { throw "The $($r[0]) run can't be used: $($t.Detail)" }
        if ($t.Manifest.task -ne $r[0]) { throw "'$($r[1])' is a $($t.Manifest.task) run, not a $($r[0]) run." }
    }
    $cands = @(Get-TsCandidate -Settings $Settings); $ids = @($cands | ForEach-Object id)
    $results = @(Read-TsCsv -Path (Join-Path $CoverageRun 'requirement-results.csv')) + @(Read-TsCsv -Path (Join-Path $PilotRun 'requirement-results.csv'))
    $numbers = @{ coverage = @{}; hours = @{}; cost = @{} }
    foreach ($x in Read-TsCsv -Path (Join-Path $CoverageRun 'coverage.csv')) { if ($x.Platform -eq 'All') { $numbers.coverage[$x.Tool] = $x.Percent } }
    foreach ($x in Read-TsCsv -Path (Join-Path $PilotRun 'effort.csv')) { $numbers.hours[$x.Tool] = $x.Hours }
    foreach ($x in Read-TsCsv -Path (Join-Path $PilotRun 'cost.csv')) { $numbers.cost[$x.Tool] = $x.Total }
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new(); $matrix = [Collections.Generic.List[object]]::new(); $missed = @{}
    foreach ($id in $ids) { $missed[$id] = @() }
    foreach ($q in @((Get-TsRequirement -Settings $Settings).requirements)) {
        $line = [ordered]@{ Requirement = $q.id; Type = $q.type; Text = $q.text }
        foreach ($id in $ids) {
            $x = @($results | Where-Object { $_.Requirement -eq $q.id -and $_.Tool -eq $id }) | Select-Object -First 1
            $line[$id] = if ($x) { "$($x.Result) ($($x.Detail))" } else { 'not measured' }
            if ($q.type -eq 'must' -and (-not $x -or $x.Result -ne 'supported')) { $missed[$id] += $q.id }
        }
        $matrix.Add([pscustomobject]$line)
    }
    foreach ($id in $ids) { $rows.Add((New-TsCheck -Id 'MUSTS' -Status Info -Subject $id -Detail $(if ($missed[$id].Count) { "missed $($missed[$id] -join ', ')" } else { 'supported every must' }))) }
    Write-TsCsv -Path (Join-Path $out 'matrix.csv') -Rows $matrix.ToArray() -Columns (@('Requirement', 'Type', 'Text') + $ids)

    $md = @("# Numbers for the selection decision record: $((Get-TsFunction -Id $Settings.function).name)", '',
        "From the coverage and pilot runs, as of $(ConvertTo-TsUtc $AsOf). Copy them into the record. The decision, the best argument for the other option and the signatures are the agency's.", '',
        '| Tool | Musts missed | Coverage | Analyst hours | Cost |', '|---|---|---|---|---|')
    foreach ($id in $ids) { $md += "| $id | $(if ($missed[$id].Count) { $missed[$id] -join ', ' } else { 'none' }) | $($numbers.coverage[$id])% | $($numbers.hours[$id]) | $($numbers.cost[$id]) |" }
    Write-TsText -Path (Join-Path $out 'decision-numbers.md') -Text (($md -join "`n") + "`n")

    $closed = @{}
    if (Test-TsInput -Settings $Settings -Name gaps) {
        foreach ($g in @(Read-TsCsv -Path $Settings.inputs.gaps)) {
            $bad = @(Test-TsGapRecord -Gap $g -Missed $missed -AsOf $AsOf)
            if (-not $bad.Count) { $closed["$($g.tool)|$($g.requirement)"] = $true }
            $rows.Add((New-TsCheck -Id $g.id -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject "$($g.tool) misses $($g.requirement)" -Detail $(if ($bad.Count) { $bad -join '; ' } else { "$($g.disposition); approver $($g.approver); review by $($g.reviewBy)" })))
        }
    }
    if (Test-TsInput -Settings $Settings -Name decision) {
        $end = if (Test-TsInput -Settings $Settings -Name pilot) { "$((Read-TsJson -Path $Settings.inputs.pilot).end)" } else { '' }
        foreach ($c in Test-TsDecisionRecord -Decision (Read-TsJson -Path $Settings.inputs.decision) -Candidates $cands -Missed $missed -Closed $closed -Numbers $numbers -PilotEnd $end) { $rows.Add($c) }
    }
    Complete-TsRun -Task decision -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings
}
