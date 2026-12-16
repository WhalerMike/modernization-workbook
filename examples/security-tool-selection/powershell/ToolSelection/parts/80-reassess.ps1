# Chapter 08: what changed since the last approved snapshot, and the whole case in one run.

function Get-TsTrigger {
    <#
    .SYNOPSIS
        The guide's reassessment triggers found between two snapshots and in the case's records: a FedRAMP
        listing that changed, a security plan added to or lost from the licenses, a notice date that is near,
        and a decision or gap review that is due.
    .EXAMPLE
        Get-TsTrigger -Settings $s -Baseline (Read-TsSnapshot out/last) -Snapshot (Read-TsSnapshot out/snapshot) -AsOf 2026-12-15
    #>
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][hashtable]$Baseline, [Parameter(Mandatory)][hashtable]$Snapshot, [Parameter(Mandatory)][string]$AsOf)
    $now = Get-TsDate $AsOf
    $hit = { param($id, $subject, $detail) [pscustomobject][ordered]@{ Trigger = $id; Subject = $subject; Detail = $detail; Record = '' } }
    foreach ($c in @(Get-TsCandidate -Settings $Settings | Where-Object { "$($_.fedrampId)".Trim() })) {
        $a = @($Baseline.fedramp.listings | Where-Object { $_.id -eq $c.fedrampId }) | Select-Object -First 1
        $b = @($Snapshot.fedramp.listings | Where-Object { $_.id -eq $c.fedrampId }) | Select-Object -First 1
        if ($a -and -not $b) { & $hit "fedramp:$($c.id)" $c.tool "$($c.fedrampId) is no longer listed" }
        elseif ($b -and -not $a) { & $hit "fedramp:$($c.id)" $c.tool "$($c.fedrampId) is newly listed: $($b.status), $($b.class)" }
        elseif ($a -and $b -and ("$($a.status)|$($a.class)|$($a.offering)" -ne "$($b.status)|$($b.class)|$($b.offering)")) { & $hit "fedramp:$($c.id)" $c.tool "was $($a.offering), $($a.status), $($a.class); is $($b.offering), $($b.status), $($b.class)" }
    }
    $was = @(Get-TsOwnedPlan -Licenses $Baseline.licenses | ForEach-Object Plan | Sort-Object -Unique)
    $is = @(Get-TsOwnedPlan -Licenses $Snapshot.licenses | ForEach-Object Plan | Sort-Object -Unique)
    foreach ($p in $is) { if ($p -notin $was) { & $hit "plan:$p" $p 'a security plan the licenses now include' } }
    foreach ($p in $was) { if ($p -notin $is) { & $hit "plan:$p" $p 'a security plan the licenses no longer include' } }
    foreach ($t in @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name tools) | Where-Object { $_.function -eq $Settings.function -and $_.status -eq 'active' -and "$($_.noticeBy)".Trim() })) {
        $days = [int]((Get-TsDate $t.noticeBy).Date - $now.Date).TotalDays
        if ($days -le [int]$Settings.renewalWarnDays) { & $hit "notice:$($t.noticeBy)" $t.tool "$days day(s) to the contract's notice date" }
    }
    if (Test-TsInput -Settings $Settings -Name decision) {
        $due = "$(Get-TsV (Read-TsJson -Path $Settings.inputs.decision) 'nextReview')"
        if (-not (Test-TsPlaceholder $due) -and (Get-TsDate $due) -le $now) { & $hit "review:$due" 'Decision record' "its review was due on $due" }
    }
    if (Test-TsInput -Settings $Settings -Name gaps) {
        foreach ($g in Read-TsCsv -Path $Settings.inputs.gaps) { if ("$($g.reviewBy)".Trim() -and (Get-TsDate $g.reviewBy) -le $now) { & $hit "gap:$($g.id):$($g.reviewBy)" "Gap $($g.id)" "its review was due on $($g.reviewBy)" } }
    }
}

function Invoke-TsReassess {
    <#
    .SYNOPSIS
        Compares the last approved snapshot with a new one and reports every reassessment trigger. A trigger
        fails the run until the trigger log (inputs.triggers) names the record that handled it. Writes
        changes.csv.
    .EXAMPLE
        Invoke-TsReassess -Settings $s -BaselinePath out/last -SnapshotPath out/snapshot -OutputPath out/reassess -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$BaselinePath, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $found = @(Get-TsTrigger -Settings $Settings -Baseline (Read-TsSnapshot -Path $BaselinePath) -Snapshot (Read-TsSnapshot -Path $SnapshotPath) -AsOf $AsOf)
    if (Test-TsInput -Settings $Settings -Name triggers) {
        $log = @(Read-TsCsv -Path $Settings.inputs.triggers)
        foreach ($f in $found) { $f.Record = "$(@($log | Where-Object { $_.trigger -eq $f.Trigger } | ForEach-Object record) | Select-Object -First 1)".Trim() }
    }
    $out = New-TsRunFolder -OutputPath $OutputPath; $i = 0
    $rows = @(foreach ($f in $found) {
            $i++
            New-TsCheck -Id ('TRG-{0:d2}' -f $i) -Status $(if ($f.Record) { 'Pass' } else { 'Fail' }) -Subject $f.Subject -Detail $(if ($f.Record) { "$($f.Detail); handled in $($f.Record)" } else { "$($f.Detail); not in the trigger log ($($f.Trigger))" })
        })
    if (-not $rows.Count) { $rows = @(New-TsCheck -Id 'TRG-00' -Status Pass -Subject 'No trigger' -Detail 'nothing changed that calls for a reassessment') }
    Write-TsCsv -Path (Join-Path $out 'changes.csv') -Rows $found -Columns Trigger, Subject, Detail, Record
    Complete-TsRun -Task reassess -Rows $rows -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}

function Invoke-TsRunAll {
    <#
    .SYNOPSIS
        Every check the case has inputs for, in the guide's order, each recorded as evidence when -EvidencePath
        is given. A check whose inputs aren't there yet is listed as 'Not yet'; a check that throws is an error
        and the run goes on.
    .EXAMPLE
        Invoke-TsRunAll -Settings $s -SnapshotPath out/snapshot -RunRoot out/case -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$RunRoot, [Parameter(Mandatory)][string]$AsOf,
        [string]$BaselinePath, [string]$EvidencePath, [string]$ChangeRecord = '',
        [string[]]$Tasks = @('inventory', 'requirement', 'authorization', 'coverage', 'pilot', 'decision', 'change', 'retirement', 'reassess'))
    $needs = @{
        inventory = @('tools'); requirement = @('requirement'); authorization = @('candidates')
        coverage = @('requirement', 'candidates', 'inventory', 'coverage')
        pilot = @('requirement', 'candidates', 'pilot', 'results', 'rawEvidence', 'hours', 'costs')
        decision = @('requirement', 'candidates', 'inventory', 'coverage', 'pilot', 'results', 'rawEvidence', 'hours', 'costs')
        change = @('change', 'inventory', 'reporting', 'rules', 'logs'); retirement = @('change', 'retirement', 'softwareBefore', 'softwareAfter')
        reassess = @('tools', 'candidates')
    }
    New-Item -ItemType Directory -Force -Path $RunRoot | Out-Null
    # Coverage is measured as of the pilot's last day, so a case run months later doesn't call every device stale.
    $coverAsOf = $AsOf
    if (Test-TsInput -Settings $Settings -Name pilot) {
        $pilotEnd = (Get-TsDate (Read-TsJson -Path $Settings.inputs.pilot).end).AddHours(12)
        if ($pilotEnd -lt (Get-TsDate $AsOf)) { $coverAsOf = ConvertTo-TsUtc $pilotEnd }
    }
    $p = @{ Settings = $Settings; AsOf = $AsOf }
    foreach ($task in $Tasks) {
        if (-not $needs.Contains($task)) { throw "Unknown task '$task'." }
        $miss = @($needs[$task] | Where-Object { -not (Test-TsInput -Settings $Settings -Name $_) })
        if ($task -eq 'reassess' -and -not $BaselinePath) { $miss += 'an approved snapshot' }
        if ($miss.Count) { [pscustomobject]@{ Task = $task; Result = 'Not yet'; Fails = 0; Record = ''; Detail = "waiting for: $($miss -join ', ')" }; continue }
        $p.OutputPath = Join-Path $RunRoot $task; $r = $null; $err = ''
        try {
            $r = switch ($task) {
                'inventory' { Invoke-TsInventory @p -SnapshotPath $SnapshotPath }
                'requirement' { Invoke-TsRequirement @p }
                'authorization' { Invoke-TsAuthorization @p -SnapshotPath $SnapshotPath }
                'coverage' { Invoke-TsCoverage -Settings $Settings -OutputPath $p.OutputPath -AsOf $coverAsOf }
                'pilot' { Invoke-TsPilot @p }
                'decision' { Invoke-TsDecision @p -CoverageRun (Join-Path $RunRoot 'coverage') -PilotRun (Join-Path $RunRoot 'pilot') }
                'change' { Invoke-TsChange @p }
                'retirement' { Invoke-TsRetirement @p }
                'reassess' { Invoke-TsReassess @p -BaselinePath $BaselinePath -SnapshotPath $SnapshotPath }
            }
        } catch { $err = $_.Exception.Message }
        $rec = ''
        if ($r -and $EvidencePath) { $rec = '{0:d4}' -f (Write-TsEvidence -EvidencePath $EvidencePath -RunPath $r.OutputPath -AsOf $AsOf -ChangeRecord $ChangeRecord -Command "case run: $task").Sequence }
        [pscustomobject]@{ Task = $task; Result = $(if ($err) { 'Error' } else { $r.Result }); Fails = $(if ($r) { @($r.Rows | Where-Object Status -EQ 'Fail').Count } else { 0 }); Record = $rec; Detail = $err }
    }
}
