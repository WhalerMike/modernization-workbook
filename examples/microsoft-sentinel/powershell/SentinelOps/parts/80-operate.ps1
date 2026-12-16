# Chapter 08: what changed since the approved snapshot, rule health, and every check in one run.

function Get-SnDrift {
    <#
    .SYNOPSIS
        What changed between two snapshots: rules added, removed or edited, retention shortened or a plan
        changed, connectors and export rules that went away, and roles granted. Each has an item name that the
        change log can quote.
    .EXAMPLE
        Get-SnDrift -Baseline (Read-SnSnapshot out/approved) -Snapshot (Read-SnSnapshot out/snapshot)
    #>
    param([Parameter(Mandatory)][hashtable]$Baseline, [Parameter(Mandatory)][hashtable]$Snapshot)
    $hit = { param($item, $detail) [pscustomobject][ordered]@{ Item = $item; Detail = $detail; Record = '' } }
    $title = { param($r) "$(Get-SnV $r.properties 'displayName')" }
    $was = @{}; foreach ($r in $Baseline.rules.items) { $was["$($r.name)"] = $r }
    $is = @{}; foreach ($r in $Snapshot.rules.items) { $is["$($r.name)"] = $r }
    foreach ($k in ($is.Keys | Sort-Object)) {
        if (-not $was.Contains($k)) { & $hit "rule:$(& $title $is[$k])" 'a new rule'; continue }
        $diff = @(foreach ($q in $was[$k].properties.Keys) { if ($q -ne 'lastModifiedUtc' -and -not (Test-SnSame -Library @{ $q = $was[$k].properties[$q] } -Deployed $is[$k].properties)) { "$q" } })
        if ($diff.Count) { & $hit "rule:$(& $title $was[$k])" "changed: $($diff -join ', ')" }
    }
    foreach ($k in ($was.Keys | Sort-Object)) { if (-not $is.Contains($k)) { & $hit "rule:$(& $title $was[$k])" 'the rule is gone' } }
    foreach ($a in ($Baseline.tables.items | Sort-Object { "$($_.name)" })) {
        $b = @($Snapshot.tables.items | Where-Object { $_.name -eq $a.name }) | Select-Object -First 1; $d = @()
        if (-not $b) { & $hit "table:$($a.name)" 'the table is gone'; continue }
        if ("$(Get-SnV $a.properties 'plan')" -ne "$(Get-SnV $b.properties 'plan')") { $d += "plan was $(Get-SnV $a.properties 'plan'), is $(Get-SnV $b.properties 'plan')" }
        foreach ($q in @('retentionInDays', 'searchable'), @('totalRetentionInDays', 'retrievable')) {
            $x = [double](Get-SnV $a.properties $q[0]); $y = [double](Get-SnV $b.properties $q[0])
            if ($y -lt $x) { $d += "$($q[1]) for $y days, was $x" }
        }
        if ($d.Count) { & $hit "table:$($a.name)" ($d -join '; ') }
    }
    foreach ($set in @('connectors', 'connector', 'kind'), @('exports', 'export', 'name')) {
        $now = @($Snapshot[$set[0]].items | ForEach-Object { "$($_.name)" })
        foreach ($a in ($Baseline[$set[0]].items | Sort-Object { "$($_.name)" })) { if ("$($a.name)" -notin $now) { & $hit "$($set[1]):$($a[$set[2]])" "the $($set[1]) is gone" } }
    }
    $key = { param($a) "$(Get-SnV $a.properties 'principalId')/$(("$(Get-SnV $a.properties 'roleDefinitionId')" -split '/')[-1])" }
    $had = @($Baseline.access.items | ForEach-Object { & $key $_ })
    foreach ($a in $Snapshot.access.items) { $k = & $key $a; if ($k -notin $had) { & $hit "access:$k" 'a role was granted on this workspace' } }
}

function Invoke-SnOperate {
    <#
    .SYNOPSIS
        The monthly run: every change since the approved snapshot, which fails until the change log
        (inputs.changes) names its record (DF); rules that failed to run (RH); and rule changes made by anyone
        but the deployment identity (RA). When Sentinel's health or audit data isn't available, RH and RA say
        so and warn: no data isn't no failures. Writes drift.csv.
    .EXAMPLE
        Invoke-SnOperate -Settings $s -BaselinePath out/approved -SnapshotPath out/snapshot -OutputPath out/operate -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$BaselinePath, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $base = Read-SnSnapshot -Path $BaselinePath; $snap = Read-SnSnapshot -Path $SnapshotPath
    $why = Get-SnExplanation -Settings $Settings -AsOf $AsOf
    $log = @(if (Test-SnInput -Settings $Settings -Name changes) { Read-SnCsv -Path $Settings.inputs.changes })
    $found = @(Get-SnDrift -Baseline $base -Snapshot $snap)
    $rows = [Collections.Generic.List[object]]::new(); $n = 0
    foreach ($f in $found) {
        $n++
        # A record covers a change only when it was made after the approved snapshot was taken.
        $f.Record = "$(@($log | Where-Object { $_.item -eq $f.Item -and "$($_.record)".Trim() -and "$($_.changedOn)".Trim() -and (Get-SnDate $_.changedOn) -ge (Get-SnDate $base.asOf).Date } | ForEach-Object record) | Select-Object -First 1)"
        $rows.Add((New-SnCheck -Id ('DF-{0:d2}' -f $n) -Status $(if ($f.Record) { 'Pass' } else { 'Fail' }) -Subject $f.Item -Detail $(if ($f.Record) { "$($f.Detail); $($f.Record)" } else { "$($f.Detail); not in the change log" })))
    }
    if (-not $n) { $rows.Add((New-SnCheck -Id 'DF-00' -Status Pass -Subject 'Changes' -Detail 'nothing that matters changed since the approved snapshot')) }
    $n = 0
    if (-not $snap.rulehealth.available) { $rows.Add((New-SnCheck -Id 'RH-00' -Status Warn -Subject 'Rule health' -Detail 'not available in this workspace; Chapter 05 still finds a rule that was turned off')) }
    elseif (-not @($snap.rulehealth.items).Count) { $rows.Add((New-SnCheck -Id 'RH-00' -Status Pass -Subject 'Rule health' -Detail 'no rule failed in the last 7 days')) }
    else { foreach ($h in $snap.rulehealth.items) { $n++; $k = "health:$($h.RuleName)"; $ok = $why.Contains($k); $rows.Add((New-SnCheck -Id ('RH-{0:d2}' -f $n) -Status $(if ($ok) { 'Pass' } else { 'Fail' }) -Subject "$($h.RuleName)" -Detail "failed $($h.Failures) time(s) in 7 days: $($h.Reason)$(if ($ok) { "; $($why[$k].record)" })")) } }
    $who = "$($Settings.deploymentIdentity)"; $n = 0
    if (-not $snap.ruleaudit.available) { $rows.Add((New-SnCheck -Id 'RA-00' -Status Warn -Subject 'Rule changes' -Detail 'audit data isn''t available in this workspace')) }
    else {
        $odd = @($snap.ruleaudit.items | Where-Object { "$($_.Caller)" -ne $who })
        foreach ($a in $odd) { $n++; $rows.Add((New-SnCheck -Id ('RA-{0:d2}' -f $n) -Status Fail -Subject "$($a.RuleName)" -Detail "changed $($a.Changes) time(s) by $($a.Caller), not by the deployment identity")) }
        if (-not $odd.Count) { $rows.Add((New-SnCheck -Id 'RA-00' -Status Pass -Subject 'Rule changes' -Detail "$(@($snap.ruleaudit.items).Count) in 31 days, all by the deployment identity")) }
    }
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'drift.csv') -Rows $found -Columns Item, Detail, Record
    Complete-SnRun -Task operate -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}

function Invoke-SnRunAll {
    <#
    .SYNOPSIS
        Every check, in the guide's order, each recorded as evidence when -EvidencePath is given. A check whose
        inputs aren't there yet is listed as 'Not yet'; a check that throws is an error and the run goes on.
    .EXAMPLE
        Invoke-SnRunAll -Settings $s -SnapshotPath out/snapshot -RunRoot out/case -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$RunRoot, [Parameter(Mandatory)][string]$AsOf,
        [string]$BaselinePath, [string]$EvidencePath, [string]$ChangeRecord = '',
        [string[]]$Tasks = @('inventory', 'register', 'delivery', 'retention', 'rules', 'cost', 'move', 'operate'))
    $needs = @{ inventory = @('register', 'library'); register = @('register', 'library'); delivery = @('register'); retention = @('register'); rules = @('library'); cost = @('register'); move = @('move'); operate = @() }
    New-Item -ItemType Directory -Force -Path $RunRoot | Out-Null
    foreach ($task in $Tasks) {
        if (-not $needs.Contains($task)) { throw "Unknown task '$task'." }
        $miss = @($needs[$task] | Where-Object { -not (Test-SnInput -Settings $Settings -Name $_) })
        if ($task -eq 'operate' -and -not $BaselinePath) { $miss += 'an approved snapshot' }
        if ($miss.Count) { [pscustomobject]@{ Task = $task; Result = 'Not yet'; Fails = 0; Record = ''; Detail = "waiting for: $($miss -join ', ')" }; continue }
        $p = @{ Settings = $Settings; AsOf = $AsOf; OutputPath = (Join-Path $RunRoot $task) }; $r = $null; $err = ''
        if ($task -ne 'register') { $p.SnapshotPath = $SnapshotPath }
        if ($task -eq 'operate') { $p.BaselinePath = $BaselinePath }
        try {
            $r = switch ($task) {
                'inventory' { Invoke-SnInventory @p }
                'register' { Invoke-SnRegister @p }
                'delivery' { Invoke-SnDelivery @p }
                'retention' { Invoke-SnRetention @p }
                'rules' { Invoke-SnRules @p }
                'cost' { Invoke-SnCost @p }
                'move' { Invoke-SnMove @p }
                'operate' { Invoke-SnOperate @p }
            }
        } catch { $err = $_.Exception.Message }
        $rec = ''
        if ($r -and $EvidencePath) { $rec = '{0:d4}' -f (Write-SnEvidence -EvidencePath $EvidencePath -RunPath $r.OutputPath -AsOf $AsOf -ChangeRecord $ChangeRecord -Command "case run: $task").Sequence }
        [pscustomobject]@{ Task = $task; Result = $(if ($err) { 'Error' } else { $r.Result }); Fails = $(if ($r) { @($r.Rows | Where-Object Status -EQ 'Fail').Count } else { 0 }); Record = $rec; Detail = $err }
    }
}
