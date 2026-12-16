#Requires -Version 7.1
# Pester 5: reassessment, the whole-case run, the requirements and the evidence chain (Chapter 08).
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '../powershell/ToolSelection/ToolSelection.psm1') -Force
    $script:Fx = Join-Path $PSScriptRoot 'fixtures'
    $script:June = Join-Path $Fx 'snapshots/2026-06-22'
    $script:December = Join-Path $Fx 'snapshots/2026-12-15'
    $script:Ev = Join-Path $TestDrive 'evidence'
    $script:Rows = @(Invoke-TsRunAll -Settings (Read-TsSettings -Path (Join-Path $Fx 'settings.lab.json')) -SnapshotPath $June -RunRoot (Join-Path $TestDrive 'case') -EvidencePath $Ev -AsOf 2026-10-30T12:00:00Z -ChangeRecord 'CHG-LAB-0001')
    $script:Req = Get-TsRequirements
}

Describe 'Reassessment' -Tag ch08 {
    It 'passes a trigger the log handled and fails one it didn''t' {
        $r = Invoke-TsReassess -Settings (Read-TsSettings -Path (Join-Path $Fx 'settings.reassess.json')) -BaselinePath $June -SnapshotPath $December -OutputPath (Join-Path $TestDrive 're') -AsOf 2026-12-15
        @($r.Rows | ForEach-Object Status) | Should -Be @('Pass', 'Fail')
        $r.Rows[0].Detail | Should -Match 'Class C.*Class D.*CHG-LAB-0031'
        $r.Rows[1].Detail | Should -Match 'plan:INSIDER_RISK'
    }
    It 'finds a notice date that is near and a gap review that is due' {
        $s = Read-TsSettings -Path (Join-Path $Fx 'settings.reassess.json')
        $t = @(Get-TsTrigger -Settings $s -Baseline (Read-TsSnapshot -Path $December) -Snapshot (Read-TsSnapshot -Path $December) -AsOf 2027-02-01)
        @($t | ForEach-Object Trigger) | Should -Be @('notice:2027-06-30', 'gap:GAP-1:2027-01-31')
    }
    It 'says so when nothing changed' {
        $r = Invoke-TsReassess -Settings (Read-TsSettings -Path (Join-Path $Fx 'settings.reassess.json')) -BaselinePath $December -SnapshotPath $December -OutputPath (Join-Path $TestDrive 're2') -AsOf 2026-12-15
        $r.Rows[0].Id | Should -Be 'TRG-00'
    }
}

Describe 'The case run' -Tag ch08 {
    It 'runs every check it has inputs for, with no errors' {
        @($Rows | Where-Object Result -EQ 'Error').Count | Should -Be 0
        @($Rows | Where-Object Result -EQ 'Not yet' | ForEach-Object Task) | Should -Be @('reassess')
    }
    It 'measures coverage as of the pilot''s end' { @(Import-Csv (Join-Path $TestDrive 'case/coverage/coverage.csv') | Where-Object { $_.Tool -eq 'owned-edr' -and $_.Platform -eq 'All' })[0].Percent | Should -Be '91.6' }
    It 'lists a check as not yet when its inputs aren''t there' {
        $s = Read-TsSettings -Path (Join-Path $Fx 'settings.lab.json'); $s.inputs.Remove('results')
        $r = @(Invoke-TsRunAll -Settings $s -SnapshotPath $June -RunRoot (Join-Path $TestDrive 'c2') -AsOf 2026-07-01 -Tasks pilot, decision)
        $r[0].Detail | Should -Be 'waiting for: results'
        $r[1].Result | Should -Be 'Not yet'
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
}

Describe 'Evidence' -Tag ch08 {
    It 'keeps an unbroken chain' { @(Test-TsEvidence -EvidencePath $Ev | Where-Object Status -EQ 'Fail').Count | Should -Be 0 }
    It 'carries the controls and a careful claim' {
        $j = Read-TsJson -Path (Get-ChildItem (Join-Path $Ev 'records') | Sort-Object Name | Select-Object -First 1).FullName
        @($j.controls | ForEach-Object { $_.id }) | Should -Contain 'CM-8'
        $j.claim | Should -Match '^Supports'
    }
    It 'notices a changed file' {
        $e = Join-Path $TestDrive 'tampered'; Copy-Item -Recurse $Ev $e
        Add-Content (Join-Path $e 'runs/0006-decision/matrix.csv') 'x'
        @(Test-TsEvidence -EvidencePath $e | Where-Object Status -EQ 'Fail' | ForEach-Object Check) | Should -Be @('SUMS', 'CHAIN')
    }
}
