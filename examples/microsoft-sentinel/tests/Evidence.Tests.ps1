#Requires -Version 7.1
# Pester 5: the monthly run, the whole-case run, the requirements and the evidence chain (Chapter 08).
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '../powershell/SentinelOps/SentinelOps.psm1') -Force
    $script:Fx = Join-Path $PSScriptRoot 'fixtures'
    $script:November = Join-Path $Fx 'snapshots/2026-11-30'
    $script:December = Join-Path $Fx 'snapshots/2026-12-14'
    $script:Ev = Join-Path $TestDrive 'evidence'
    function script:Lab([string]$Name) { Read-SnSettings -Path (Join-Path $Fx "settings.$Name.json") }
    function script:Row($Run, [string]$Id, [string]$Subject = '*') { @($Run.Rows | Where-Object { $_.Id -like $Id -and $_.Subject -like $Subject })[0] }
    $script:Rows = @(Invoke-SnRunAll -Settings (Lab november) -SnapshotPath $November -RunRoot (Join-Path $TestDrive 'case') -EvidencePath $Ev -AsOf 2026-11-30T12:00:00Z -ChangeRecord 'CHG-LAB-0001')
    $script:Req = Get-SnRequirements
}

Describe 'The monthly run' -Tag ch08 {
    BeforeAll { $script:O = Invoke-SnOperate -Settings (Lab december) -BaselinePath $November -SnapshotPath $December -OutputPath (Join-Path $TestDrive 'op') -AsOf 2026-12-14T12:00:00Z }
    It 'finds the unrecorded changes and passes the recorded one' {
        (Row $O 'DF-*' 'rule:*').Detail | Should -Be 'changed: queryFrequency, queryPeriod; not in the change log'
        (Row $O 'DF-*' 'table:*').Detail | Should -Be 'searchable for 90 days, was 183; not in the change log'
        (Row $O 'DF-*' 'access:*').Status | Should -Be 'Pass'
        (Row $O 'DF-*' 'access:*').Detail | Should -Match 'CHG-3112'
        @($O.Rows | Where-Object Id -Like 'DF-*').Count | Should -Be 3
    }
    It 'finds the failing rule and the person who changed one' {
        (Row $O 'RH-01').Detail | Should -Match 'failed 3 time'
        (Row $O 'RA-01').Detail | Should -Match 'jordan\.lee@contoso\.example'
    }
    It 'doesn''t accept a record older than the approved snapshot' {
        $s = Lab december; $c = Import-Csv $s.inputs.changes; $c.changedOn = '2026-11-01'; $p = Join-Path $TestDrive 'c.csv'; $c | Export-Csv $p -NoTypeInformation; $s.inputs.changes = $p
        (Row (Invoke-SnOperate -Settings $s -BaselinePath $November -SnapshotPath $December -OutputPath (Join-Path $TestDrive 'op2') -AsOf 2026-12-14) 'DF-*' 'access:*').Status | Should -Be 'Fail'
    }
    It 'says so when nothing changed' {
        (Invoke-SnOperate -Settings (Lab november) -BaselinePath $November -SnapshotPath $November -OutputPath (Join-Path $TestDrive 'op3') -AsOf 2026-11-30).Rows[0].Id | Should -Be 'DF-00'
    }
    It 'warns when rule health isn''t available' {
        $o = Join-Path $Fx 'snapshots/2026-10-05'
        $r = Invoke-SnOperate -Settings (Lab october) -BaselinePath $o -SnapshotPath $o -OutputPath (Join-Path $TestDrive 'op4') -AsOf 2026-10-05
        (Row $r 'RH-00').Status | Should -Be 'Warn'
        (Row $r 'RA-00').Status | Should -Be 'Warn'
    }
    It 'notices a rule, a connector and an export rule that went away' {
        $d = Join-Path $TestDrive 'gone'; Copy-Item -Recurse (Join-Path $Fx 'workspace-november') $d
        foreach ($f in 'rules', 'connectors', 'exports') { $v = @(Read-SnJson -Path (Join-Path $d "$f.json") | ForEach-Object { $_ }); Write-SnJson -Path (Join-Path $d "$f.json") -Value @($v | Select-Object -Skip 1) }
        $x = Export-SnSnapshot -Settings (Lab november) -Runner (New-SnFixtureRunner -Path $d) -OutputPath (Join-Path $TestDrive 'gone-snap') -AsOf 2026-12-01
        $i = @(Get-SnDrift -Baseline (Read-SnSnapshot -Path $November) -Snapshot (Read-SnSnapshot -Path $x.OutputPath) | ForEach-Object Item)
        $i | Should -Be @('rule:FMP-DET-01 Impossible travel', 'connector:AzureActiveDirectory', 'export:evidence')
    }
}

Describe 'The case run' -Tag ch08 {
    It 'passes every check it has inputs for' {
        @($Rows | Where-Object Result -EQ 'Pass').Count | Should -Be 7
        @($Rows | Where-Object Result -EQ 'Not yet' | ForEach-Object Task) | Should -Be @('operate')
    }
    It 'lists a check as not yet when its inputs aren''t there' {
        $s = Lab november; $s.inputs.Remove('move')
        (Invoke-SnRunAll -Settings $s -SnapshotPath $November -RunRoot (Join-Path $TestDrive 'c2') -AsOf 2026-11-30 -Tasks move).Detail | Should -Be 'waiting for: move'
    }
}

Describe 'Requirements' -Tag ch08 {
    It 'gives every step controls and a script, and every control a title' {
        foreach ($k in $Req.steps.Keys) {
            Join-Path $PSScriptRoot "../$($Req.steps[$k].script)" | Should -Exist
            @($Req.steps[$k].controls).Count | Should -BeGreaterThan 0
            foreach ($c in $Req.steps[$k].controls) { $Req.controls.Contains($c) | Should -BeTrue -Because "$k cites $c" }
            foreach ($q in $Req.steps[$k].ksis) { $q | Should -Match '^KSI-[A-Z]{3}-[A-Z]{3}$' }
        }
        foreach ($st in $Req.stages.Keys) { foreach ($k in $Req.stages[$st]) { $Req.steps.Contains($k) | Should -BeTrue } }
    }
    It 'claims no KSI for cost' { @($Req.steps.COST.ksis).Count | Should -Be 0 }
}

Describe 'Evidence' -Tag ch08 {
    It 'keeps an unbroken chain' { @(Test-SnEvidence -EvidencePath $Ev | Where-Object Status -EQ 'Fail').Count | Should -Be 0 }
    It 'carries the controls and a careful claim' {
        $j = Read-SnJson -Path (Get-ChildItem (Join-Path $Ev 'records') | Sort-Object Name | Select-Object -First 1).FullName
        @($j.controls | ForEach-Object { $_.id }) | Should -Contain 'CM-8'
        $j.claim | Should -Match '^Supports'
    }
    It 'notices a changed file' {
        $e = Join-Path $TestDrive 'tampered'; Copy-Item -Recurse $Ev $e
        Add-Content (Join-Path $e 'runs/0004-retention/retention.csv') 'x'
        @(Test-SnEvidence -EvidencePath $e | Where-Object Status -EQ 'Fail' | ForEach-Object Check) | Should -Be @('SUMS', 'CHAIN')
    }
}
