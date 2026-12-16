#Requires -Version 7.1
# Pester 5: the kit's checks, tagged by workbook chapter. Reads the fictional fixtures; connects to nothing.
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '../powershell/ToolSelection/ToolSelection.psm1') -Force
    $script:Fx = Join-Path $PSScriptRoot 'fixtures'
    $script:June = Join-Path $Fx 'snapshots/2026-06-22'
    $script:December = Join-Path $Fx 'snapshots/2026-12-15'
    function script:Lab([string]$Name = 'lab') { Read-TsSettings -Path (Join-Path $Fx "settings.$Name.json") }
    function script:Row($Run, [string]$Id, [string]$Subject = '*') { @($Run.Rows | Where-Object { $_.Id -eq $Id -and $_.Subject -like $Subject })[0] }
    function script:Csv([string]$Name, [object[]]$Rows) { $p = Join-Path $TestDrive $Name; $Rows | Export-Csv -LiteralPath $p -NoTypeInformation; $p }
}

Describe 'Settings and files' -Tag ch01 {
    It 'refuses a cloud it doesn''t know' {
        $s = Read-TsJson -Path (Join-Path $Fx 'settings.lab.json'); $s.cloud = 'other'; $p = Join-Path $TestDrive 's.json'; Write-TsJson -Path $p -Value $s
        { Read-TsSettings -Path $p } | Should -Throw '*gcc or commercial*'
    }
    It 'refuses a function it doesn''t know' {
        $s = Read-TsJson -Path (Join-Path $Fx 'settings.lab.json'); $s.function = 'nope'; $p = Join-Path $TestDrive 's2.json'; Write-TsJson -Path $p -Value $s
        { Read-TsSettings -Path $p } | Should -Throw '*functions.json*'
    }
    It 'never empties a folder it didn''t write' {
        $d = Join-Path $TestDrive 'mine'; New-Item -ItemType Directory $d | Out-Null; Set-Content (Join-Path $d 'keep.txt') 'x'
        { New-TsRunFolder -OutputPath $d } | Should -Throw '*didn''t write*'
        Join-Path $d 'keep.txt' | Should -Exist
    }
}

Describe 'Snapshot and register' -Tag ch01 {
    It 'reads licenses and only the candidates'' listings' {
        $r = Export-TsSnapshot -Settings (Lab) -Runner (New-TsFixtureRunner -Path (Join-Path $Fx 'tenant-june')) -OutputPath (Join-Path $TestDrive 'snap') -AsOf 2026-06-22
        $r.Result | Should -Be 'Pass'
        @((Read-TsSnapshot -Path $r.OutputPath).fedramp.listings | ForEach-Object { $_.id }) | Should -Be @('FX-FABRIKAM-01', 'FX-OWNED-01', 'FX-PROSEWARE-02', 'FX-TAILSPIN-01')
    }
    It 'stops when the Marketplace data has changed shape' {
        $run = @{ Mode = 'Fixture'; Licenses = { @() }; Marketplace = { @{ items = @() } } }
        { Export-TsSnapshot -Settings (Lab) -Runner $run -OutputPath (Join-Path $TestDrive 'snap2') -AsOf 2026-06-22 } | Should -Throw '*no Products list*'
    }
    It 'refuses a snapshot that was edited' {
        $d = Join-Path $TestDrive 'edited'; Copy-Item -Recurse $June $d; Add-Content (Join-Path $d 'licenses.json') ' '
        { Read-TsSnapshot -Path $d } | Should -Throw '*changed since its manifest*'
    }
    It 'marks each function and finds the plan the register misses' {
        $r = Invoke-TsInventory -Settings (Lab) -SnapshotPath $June -OutputPath (Join-Path $TestDrive 'inv') -AsOf 2026-06-22
        $m = @{}; Import-Csv (Join-Path $r.OutputPath 'functions.csv') | ForEach-Object { $m[$_.Function] = $_.Mark }
        $m['endpoint-detection'] | Should -Be 'owned but off'
        $m['email-security'] | Should -Be 'one tool' -Because 'Plan 1 and Plan 2 of one product are one tool'
        $m['siem'] | Should -Be 'overlap'
        $m['cloud-posture'] | Should -Be 'nothing'
        (Row $r 'PL-04').Detail | Should -Match 'ADALLOM_S_STANDALONE'
        (Row $r 'TL-08').Detail | Should -Be 'no owner'
        (Row $r 'TL-01').Detail | Should -Be '100 day(s) to the notice date'
    }
    It 'ignores a plan that isn''t provisioned and a license with no units' {
        $l = @(@{ sku = 'A'; status = 'Enabled'; enabled = 5; assigned = 0; plans = @(@{ name = 'ATA'; status = 'Disabled' }) }, @{ sku = 'B'; status = 'Enabled'; enabled = 0; assigned = 0; plans = @(@{ name = 'WINDEFATP'; status = 'Success' }) })
        @(Get-TsOwnedPlan -Licenses $l).Count | Should -Be 0
    }
}

Describe 'Requirement and plan' -Tag ch02 {
    It 'passes the signed record' { (Invoke-TsRequirement -Settings (Lab) -OutputPath (Join-Path $TestDrive 'r1') -AsOf 2026-06-22).Result | Should -Be 'Pass' }
    It 'finds the draft''s faults' {
        $r = Invoke-TsRequirement -Settings (Lab 'draft-shortlist') -OutputPath (Join-Path $TestDrive 'r2') -AsOf 2026-06-22
        (Row $r 'EDR-2').Detail | Should -Match 'Fabrikam'
        (Row $r 'EDR-3').Detail | Should -Be 'no passMark'
        (Row $r 'EDR-5').Detail | Should -Be 'no source'
        (Row $r 'SIGN').Detail | Should -Match 'platformOwner'
        (Row $r 'PLAN-03').Status | Should -Be 'Fail'
    }
    It 'gives a record the same hash with Windows line endings' {
        $a = Join-Path $TestDrive 'a.json'; $b = Join-Path $TestDrive 'b.json'
        [IO.File]::WriteAllText($a, "{`n}`n"); [IO.File]::WriteAllText($b, "{`r`n}`r`n")
        Get-TsRecordHash -Path $a | Should -Be (Get-TsRecordHash -Path $b)
    }
}

Describe 'Authorization' -Tag ch03 {
    It 'catches the wrong edition and an offering in process' {
        $r = Invoke-TsAuthorization -Settings (Lab 'draft-shortlist') -SnapshotPath $June -OutputPath (Join-Path $TestDrive 'a1') -AsOf 2026-06-22
        (Row $r 'proseware').Detail | Should -Match 'belongs to ''Proseware Detect Commercial'''
        (Row $r 'tailspin').Status | Should -Be 'Fail'
    }
    It 'passes the final shortlist' { (Invoke-TsAuthorization -Settings (Lab) -SnapshotPath $June -OutputPath (Join-Path $TestDrive 'a2') -AsOf 2026-06-22).Result | Should -Be 'Pass' }
    It 'asks for the boundary treatment of a Class D offering' {
        $s = Lab; $c = Import-Csv $s.inputs.candidates; $c[0].note = ''; $s.inputs.candidates = Csv 'c.csv' $c
        (Row (Invoke-TsAuthorization -Settings $s -SnapshotPath $December -OutputPath (Join-Path $TestDrive 'a3') -AsOf 2026-12-15) 'owned-edr').Detail | Should -Match 'boundary treatment'
    }
    It 'needs both the owned and the current tool' {
        $s = Lab; $c = Import-Csv $s.inputs.candidates; $c[1].disposition = 'dropped'; $c[1].note = 'x'; $s.inputs.candidates = Csv 'c2.csv' $c
        (Row (Invoke-TsAuthorization -Settings $s -SnapshotPath $June -OutputPath (Join-Path $TestDrive 'a4') -AsOf 2026-06-22) 'LIST').Detail | Should -Match 'current'
    }
}

Describe 'Coverage' -Tag ch04 {
    It 'compares short names and keeps an address whole' {
        Get-TsDeviceKey 'SRV-01.contoso.example' | Should -Be 'srv-01'
        Get-TsDeviceKey '10.0.0.5' | Should -Be '10.0.0.5'
    }
    It 'doesn''t count a stale device' {
        $r = Invoke-TsCoverage -Settings (Lab) -OutputPath (Join-Path $TestDrive 'c1') -AsOf 2026-07-31T12:00:00Z
        (Row $r 'EDR-1' 'owned-edr').Detail | Should -Match '11 of 12 \(91\.6%\).*ws-006 \(stale\)'
        (Row $r 'EDR-1' 'current-edr').Status | Should -Be 'Fail'
        (Row $r 'EDR-5' 'current-edr').Status | Should -Be 'Warn' -Because 'a missed should is a warning'
        (Row $r 'UNKNOWN').Detail | Should -Match 'old-09'
    }
    It 'rounds a percentage down' { Get-TsPercent -Part 9496 -Whole 10000 | Should -Be '94.9' }
    It 'stops when two inventory names shorten to one' {
        $inv = @([pscustomobject]@{ DeviceName = 'web.a.example'; Platform = 'Linux' }, [pscustomobject]@{ DeviceName = 'web.b.example'; Platform = 'Linux' })
        { Get-TsCoverage -Inventory $inv -Seen @() } | Should -Throw '*same name*'
    }
    It 'measures another scope and one tool' {
        $r = Invoke-TsCoverage -Settings (Lab) -OutputPath (Join-Path $TestDrive 'c2') -AsOf 2026-07-31T12:00:00Z -Tool owned-edr -InventoryPath (Join-Path $Fx 'case/inventory.csv') -CoveragePath (Join-Path $Fx 'case/coverage')
        @($r.Rows | ForEach-Object Subject | Sort-Object -Unique) | Should -Be @('owned-edr')
    }
}

Describe 'Pilot results' -Tag ch05 {
    BeforeAll { $script:P = Invoke-TsPilot -Settings (Lab) -OutputPath (Join-Path $TestDrive 'p1') -AsOf 2026-07-31 }
    It 'finds the device with two active products' { (Row $P 'AVMODE').Detail | Should -Match 'ws-003 is Normal' }
    It 'counts the retest and still shows the first miss' { (Row $P 'T2' 'owned-edr').Detail | Should -Match 'run 2; the first was a miss' }
    It 'fails a timed test over its pass mark' { (Row $P 'T4' 'owned-edr').Status | Should -Be 'Fail' }
    It 'flags hours by different people and an estimated volume' {
        (Row $P 'EFFORT' 'owned-edr').Detail | Should -Match 'analyst-2'
        (Row $P 'COST' 'owned-edr').Detail | Should -Match 'estimate'
    }
    It 'fails a first-year price used for later years' {
        $s = Lab; $c = Import-Csv $s.inputs.costs; $c | Where-Object { $_.basis -eq 'renewal' } | ForEach-Object { $_.basis = 'quote' }; $s.inputs.costs = Csv 'cost.csv' $c
        (Row (Invoke-TsPilot -Settings $s -OutputPath (Join-Path $TestDrive 'p2') -AsOf 2026-07-31) 'COST' 'current-edr').Detail | Should -Match 'renewal price'
    }
    It 'treats a result with no evidence, or outside a window, as a failure' {
        $s = Lab; $c = Import-Csv $s.inputs.results; $c[0].evidence = 'gone.json'; $c[1].ranAt = '2026-07-08T13:00:00Z'; $s.inputs.results = Csv 'res.csv' $c
        $r = Invoke-TsPilot -Settings $s -OutputPath (Join-Path $TestDrive 'p3') -AsOf 2026-07-31
        (Row $r 'T1' 'owned-edr').Detail | Should -Match 'not found'
        (Row $r 'T1' 'current-edr').Detail | Should -Match 'outside an approved window'
    }
    It 'refuses an amount it can''t read' { { Get-TsAmount -Value '1,250' -Where 'costs.csv' } | Should -Throw '*1250, not 1,250*' }
}

Describe 'Gaps and the decision' -Tag ch06 {
    BeforeAll {
        $script:C = (Invoke-TsCoverage -Settings (Lab) -OutputPath (Join-Path $TestDrive 'dc') -AsOf 2026-07-31T12:00:00Z).OutputPath
        $script:R = (Invoke-TsPilot -Settings (Lab) -OutputPath (Join-Path $TestDrive 'dp') -AsOf 2026-07-31).OutputPath
        function script:Decide($Settings, $Name) { Invoke-TsDecision -Settings $Settings -CoverageRun $C -PilotRun $R -OutputPath (Join-Path $TestDrive $Name) -AsOf 2026-08-10 }
        function script:With([scriptblock]$Change) { $s = Lab; $d = Read-TsJson -Path $s.inputs.decision; & $Change $d; $p = Join-Path $TestDrive "d-$([guid]::NewGuid()).json"; Write-TsJson -Path $p -Value $d; $s.inputs.decision = $p; $s }
    }
    It 'passes the final records and names each tool''s missed musts' {
        $r = Decide (Lab) 'd1'
        $r.Result | Should -Be 'Pass'
        (Row $r 'MUSTS' 'owned-edr').Detail | Should -Be 'missed EDR-3'
        (Row $r 'MUSTS' 'current-edr').Detail | Should -Be 'missed EDR-1'
    }
    It 'finds the draft''s faults' {
        $r = Decide (Lab 'draft-decision') 'd2'
        (Row $r 'DEC-02').Detail | Should -Match 'EDR-3'
        (Row $r 'DEC-03').Detail | Should -Match 'the record says 95, the run 91.6'
        (Row $r 'DEC-04').Detail | Should -Match 'before the pilot ended'
    }
    It 'needs a boundary when both tools stay, and then no gap is open' {
        $r = Decide (With { param($d) $d.outcome = 'both'; $d.tools = @('owned-edr', 'current-edr') }) 'd3'
        (Row $r 'DEC-01').Detail | Should -Match 'no boundary'
        (Row $r 'DEC-02').Status | Should -Be 'Pass' -Because 'each tool covers the must the other missed'
    }
    It 'refuses to call the specialist the owned tool' { (Row (Decide (With { param($d) $d.tools = @('current-edr') }) 'd4') 'DEC-01').Detail | Should -Match 'isn''t the owned tool' }
    It 'fails a gap whose review date has passed' {
        $s = Lab; $g = @(Import-Csv $s.inputs.gaps); $g[0].reviewBy = '2026-08-01'; $s.inputs.gaps = Csv 'g.csv' $g
        (Row (Decide $s 'd5') 'GAP-1').Detail | Should -Match 'has passed'
    }
    It 'refuses a run that was edited' {
        $d = Join-Path $TestDrive 'edited-run'; Copy-Item -Recurse $R $d; Add-Content (Join-Path $d 'cost.csv') 'x'
        { Invoke-TsDecision -Settings (Lab) -CoverageRun $C -PilotRun $d -OutputPath (Join-Path $TestDrive 'd6') -AsOf 2026-08-10 } | Should -Throw '*can''t be used*'
    }
}

Describe 'Change and retirement' -Tag ch07 {
    It 'finds the unwatched days, the untested rule and the log with no home' {
        $r = Invoke-TsChange -Settings (Lab) -OutputPath (Join-Path $TestDrive 'ch') -AsOf 2026-09-21
        (Row $r 'CHG-01').Detail | Should -Match 'ws-004 \(2 day\(s\), first 2026-09-16\)'
        (Row $r 'CHG-02').Detail | Should -Match 'Macro starts a shell'
        (Row $r 'CHG-03').Detail | Should -Match 'Device timeline'
        @(Import-Csv (Join-Path $r.OutputPath 'monitoring-gaps.csv')).Count | Should -Be 2
    }
    It 'finds what is left of the old tool' {
        $r = Invoke-TsRetirement -Settings (Lab) -OutputPath (Join-Path $TestDrive 'rt') -AsOf 2026-10-30
        (Row $r 'RET-01').Detail | Should -Be '10 install(s) before, 1 now'
        (Row $r 'RET-06').Detail | Should -Be 'still there'
        (Row $r 'RET-07').Detail | Should -Match 'no evidence'
    }
    It 'doesn''t trust an empty query that never found anything' {
        $s = Lab; $s.inputs.softwareBefore = Csv 'sw.csv' @([pscustomobject]@{ SoftwareVendor = 'contoso'; SoftwareName = 'x'; SoftwareVersion = '1'; Devices = 1 })
        (Row (Invoke-TsRetirement -Settings $s -OutputPath (Join-Path $TestDrive 'rt2') -AsOf 2026-10-30) 'RET-01').Detail | Should -Match 'proves nothing'
    }
}
