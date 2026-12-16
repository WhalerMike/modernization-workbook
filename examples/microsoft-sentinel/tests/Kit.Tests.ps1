#Requires -Version 7.1
# Pester 5: the kit's checks, tagged by workbook chapter. Reads the fictional fixtures; connects to nothing.
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '../powershell/SentinelOps/SentinelOps.psm1') -Force
    $script:Fx = Join-Path $PSScriptRoot 'fixtures'
    $script:Day = @{ october = '2026-10-05'; november = '2026-11-30'; december = '2026-12-14' }
    function script:Lab([string]$Name = 'november') { Read-SnSettings -Path (Join-Path $Fx "settings.$Name.json") }
    function script:Snap([string]$Name = 'november') { Join-Path $Fx "snapshots/$($Day[$Name])" }
    function script:Run([string]$Check, [string]$Month = 'november', $Settings = $null, $Snapshot = $null) {
        $s = if ($Settings) { $Settings } else { Lab $Month }
        $p = @{ Settings = $s; AsOf = "$($Day[$Month])T12:00:00Z"; OutputPath = (Join-Path $TestDrive "run-$([guid]::NewGuid().ToString('N'))") }
        if ($Check -ne 'Register') { $p.SnapshotPath = if ($Snapshot) { $Snapshot } else { Snap $Month } }
        & "Invoke-Sn$Check" @p
    }
    function script:Row($Run, [string]$Id, [string]$Subject = '*') { @($Run.Rows | Where-Object { $_.Id -like $Id -and $_.Subject -like $Subject })[0] }
    function script:Csv([object[]]$Rows) { $p = Join-Path $TestDrive "$([guid]::NewGuid().ToString('N')).csv"; $Rows | Export-Csv -LiteralPath $p -NoTypeInformation; $p }
    function script:Changed([string]$Month, [string]$Read, [scriptblock]$Change) {
        # A snapshot with one read changed, taken again from the raw workspace files.
        $d = Join-Path $TestDrive "ws-$([guid]::NewGuid().ToString('N'))"; Copy-Item -Recurse (Join-Path $Fx "workspace-$Month") $d
        $f = Join-Path $d "$Read.json"; $v = Read-SnJson -Path $f; $v = & $Change $v; Write-SnJson -Path $f -Value $v
        (Export-SnSnapshot -Settings (Lab $Month) -Runner (New-SnFixtureRunner -Path $d) -OutputPath "$d-snap" -AsOf "$($Day[$Month])T12:00:00Z").OutputPath
    }
}

Describe 'Settings and files' -Tag ch01 {
    It 'refuses a cloud it doesn''t know' {
        $s = Read-SnJson -Path (Join-Path $Fx 'settings.october.json'); $s.cloud = 'other'; $p = Join-Path $TestDrive 's.json'; Write-SnJson -Path $p -Value $s
        { Read-SnSettings -Path $p } | Should -Throw '*gcc or commercial*'
    }
    It 'needs a workspace name' {
        $s = Read-SnJson -Path (Join-Path $Fx 'settings.october.json'); $s.workspaceName = '<workspace-name>'; $p = Join-Path $TestDrive 's2.json'; Write-SnJson -Path $p -Value $s
        { Read-SnSettings -Path $p } | Should -Throw '*no workspaceName*'
    }
    It 'never empties a folder it didn''t write' {
        $d = Join-Path $TestDrive 'mine'; New-Item -ItemType Directory $d | Out-Null; Set-Content (Join-Path $d 'keep.txt') 'x'
        { New-SnRunFolder -OutputPath $d } | Should -Throw '*didn''t write*'
        Join-Path $d 'keep.txt' | Should -Exist
    }
}

Describe 'Snapshot' -Tag ch01 {
    It 'declares only reads, each with a role and a Learn page' {
        foreach ($c in Get-SnRequiredPermission) {
            $c.Writes | Should -BeFalse
            $c.Role | Should -Be 'Microsoft Sentinel Reader'
            $c.Doc | Should -Match '^https://learn\.microsoft\.com/'
        }
        foreach ($c in (Read-SnJson -Path (Join-Path $PSScriptRoot '../config/calls.json')).calls) { if ($c.kind -eq 'arm') { $c.method | Should -Be 'GET' } else { Join-Path $PSScriptRoot "../$($c.queryFile)" | Should -Exist } }
    }
    It 'keeps every item of a list' { (Read-SnSnapshot -Path (Snap october)).tables.items.Count | Should -Be 8 }
    It 'marks rule health it couldn''t read as unavailable, not as empty' {
        (Read-SnSnapshot -Path (Snap october)).rulehealth.available | Should -BeFalse
        (Read-SnSnapshot -Path (Snap november)).rulehealth.available | Should -BeTrue
    }
    It 'stops when a read it needs fails' {
        $d = Join-Path $TestDrive 'norules'; Copy-Item -Recurse (Join-Path $Fx 'workspace-october') $d; Remove-Item (Join-Path $d 'rules.json')
        { Export-SnSnapshot -Settings (Lab october) -Runner (New-SnFixtureRunner -Path $d) -OutputPath (Join-Path $TestDrive 'x') -AsOf 2026-10-05 } | Should -Throw '*has no rules.json*'
    }
    It 'puts only plain table names in a query' {
        $c = (Read-SnJson -Path (Join-Path $PSScriptRoot '../config/calls.json')).calls | Where-Object id -EQ 'freshness'
        Get-SnQuery -Call $c -Tables SigninLogs, Syslog | Should -Match 'isfuzzy = true SigninLogs, Syslog\r?\n'
        { Get-SnQuery -Call $c -Tables 'Syslog | take 1' } | Should -Throw '*isn''t a table name*'
    }
    It 'refuses a snapshot that was edited' {
        $d = Join-Path $TestDrive 'edited'; Copy-Item -Recurse (Snap october) $d; Add-Content (Join-Path $d 'rules.json') ' '
        { Read-SnSnapshot -Path $d } | Should -Throw '*changed since its manifest*'
    }
}

Describe 'Inventory' -Tag ch01 {
    BeforeAll { $script:I = Run Inventory october }
    It 'finds the table, the rule and the person nobody explained, and the daily cap' {
        @($I.Rows | Where-Object Status -EQ 'Fail' | ForEach-Object Subject) | Should -Be @('Daily cap', 'ContosoApp_CL', 'test rule - delete me', 'principal 00000000-0000-4000-8000-0000000000a4')
    }
    It 'marks rules' {
        $m = @{}; Import-Csv (Join-Path $I.OutputPath 'rules.csv') | ForEach-Object { $m[$_.Rule] = $_.Mark }
        $m['Rare application consent'] | Should -Be 'template'
        $m['Advanced Multistage Attack Detection'] | Should -Be 'built-in'
        $m['FMP-DET-01 Impossible travel'] | Should -Be 'library'
    }
    It 'ignores a written reason past its review date' {
        $s = Lab november; $e = Import-Csv $s.inputs.explanations; $e[1].reviewBy = '2026-11-01'; $s.inputs.explanations = Csv $e
        (Row (Run Inventory november $s) 'TB-*' 'SecurityAlert').Status | Should -Be 'Fail'
    }
    It 'fails a role it doesn''t know' {
        $p = Changed november access { param($v) $v[0].properties.roleDefinitionId = '/x/roleDefinitions/11111111-2222-4333-8444-555555555555'; $v }
        (Row (Run Inventory november $null $p) 'AC-01').Detail | Should -Match 'role 11111111.*isn''t on the access list'
    }
    It 'warns about private queries and a customer-managed key' {
        (Row (Run Inventory november $null (Changed november workspace { param($v) $v.properties.publicNetworkAccessForQuery = 'Disabled'; $v })) 'WS-02').Status | Should -Be 'Warn'
        (Row (Run Inventory november $null (Changed november onboarding { param($v) $v[0].properties.customerManagedKey = $true; , $v })) 'WS-03').Status | Should -Be 'Warn'
    }
    It 'passes in November' { (Run Inventory).Result | Should -Be 'Pass' }
}

Describe 'Source register' -Tag ch02 {
    BeforeAll { $script:D = Invoke-SnRegister -Settings (Lab draft) -OutputPath (Join-Path $TestDrive 'draft') -AsOf 2026-10-05 }
    It 'finds the draft''s faults' {
        (Row $D 'RG-*' 'DNS appliances').Detail | Should -Be 'searchable for 90 days; the floor is 183'
        (Row $D 'RG-*' 'Windows events').Detail | Should -Be 'no owner'
        (Row $D 'RG-*' 'Microsoft 365 audit').Detail | Should -Match 'no rule reads it'
        (Row $D 'TD-01').Status | Should -Be 'Fail'
        (Row $D 'RX-*' 'FMP-DET-32').Detail | Should -Match 'no such rule'
        (Row $D 'RX-*' 'FMP-DET-23').Detail | Should -Match 'AzureActivity, and no row'
        (Row $D 'BA-c').Detail | Should -Be 'a source, but no rule'
    }
    It 'passes the approved register' { (Run Register october).Result | Should -Be 'Pass' }
    It 'reads the silence forms and refuses others' {
        (ConvertTo-SnSpan '30m').TotalMinutes | Should -Be 30
        (ConvertTo-SnSpan 'P2DT1H30M').TotalHours | Should -Be 49.5
        ConvertTo-SnSpan 'soon' | Should -BeNullOrEmpty
    }
    It 'stops on a library file with no tables' {
        $l = Join-Path $TestDrive 'lib'; Copy-Item -Recurse (Join-Path $PSScriptRoot '../rules') $l
        $r = Read-SnJson -Path (Join-Path $l 'FMP-DET-01.json'); $r.Remove('tables'); Write-SnJson -Path (Join-Path $l 'FMP-DET-01.json') -Value $r
        $s = Lab; $s.inputs.library = $l
        { Get-SnLibrary -Settings $s } | Should -Throw '*FMP-DET-01.json has no ''tables''*'
    }
}

Describe 'Delivery' -Tag ch03 {
    It 'finds the quiet table, the missing one, the drop and the silent alarm' {
        $r = Run Delivery october
        (Row $r 'FR-*' 'Syslog').Detail | Should -Be 'STALE: quiet for 5.3 hours; the limit is 30 minutes; tell Network'
        (Row $r 'FR-*' 'AADRiskyUsers').Detail | Should -Match 'NO DATA'
        (Row $r 'VL-01').Detail | Should -Match '^-61\.9%'
        (Row $r 'ST-01').Detail | Should -Match 'no alert came'
    }
    It 'passes in November' { (Run Delivery).Result | Should -Be 'Pass' }
    It 'measures silence at the snapshot''s time, not at the time of the check' {
        $r = Invoke-SnDelivery -Settings (Lab) -SnapshotPath (Snap) -OutputPath (Join-Path $TestDrive 'late') -AsOf 2026-12-10
        (Row $r 'FR-*' 'Syslog').Status | Should -Be 'Pass'
    }
    It 'uses the shortest limit when two sources share a table' {
        $s = Lab; $g = @(Import-Csv $s.inputs.register); $x = $g[3].PSObject.Copy(); $x.Source = 'Linux'; $x.MaxSilence = '5m'; $s.inputs.register = Csv ($g + $x)
        (Row (Run Delivery november $s) 'FR-*' 'Syslog').Detail | Should -Match 'limit is 5 minutes'
    }
    It 'refuses a silence test that is a year old' {
        $s = Lab; $s.silenceTestMaxAgeDays = 10
        (Row (Run Delivery november $s) 'ST-01').Detail | Should -Match 'more than 10 days old'
    }
    It 'accepts an explained drop' {
        $s = Lab october; $s.inputs.explanations = Csv (@(Import-Csv $s.inputs.explanations) + [pscustomobject]@{ item = 'volume:SecurityEvent'; reason = 'filtered at the source'; record = 'CHG-2988'; reviewBy = '' })
        (Row (Run Delivery october $s) 'VL-01').Status | Should -Be 'Pass'
    }
}

Describe 'Retention' -Tag ch04 {
    It 'finds the short tables, the missing one and the evidence nobody copies' {
        $r = Run Retention october
        (Row $r 'RT-*' 'Syslog').Detail | Should -Be 'searchable for 90 days, not 183'
        (Row $r 'RT-*' 'AzureActivity').Detail | Should -Be 'retrievable for 183 days, not 1095'
        (Row $r 'RT-*' 'AADRiskyUsers').Detail | Should -Be 'not in the workspace'
        (Row $r 'XP-01').Status | Should -Be 'Fail' -Because 'an export rule that is turned off copies nothing'
    }
    It 'passes in November' { (Run Retention).Result | Should -Be 'Pass' }
    It 'fails a table on another plan only when a rule reads it' {
        $p = Changed november tables { param($v) foreach ($t in $v) { if ($t.name -in 'Syslog', 'CommonSecurityLog') { $t.properties.plan = 'Auxiliary' } }; $v }
        $r = Run Retention november $null $p
        (Row $r 'RT-*' 'Syslog').Detail | Should -Match 'Auxiliary plan, so FMP-DET-15 can''t read it'
        (Row $r 'RT-*' 'CommonSecurityLog').Status | Should -Be 'Pass'
    }
}

Describe 'Rules' -Tag ch05 {
    BeforeAll { $script:R = Run Rules october }
    It 'finds every way a rule can differ' {
        (Row $R 'DR-*' 'FMP-DET-11').Detail | Should -Be 'differs from the library: query'
        (Row $R 'DR-*' 'FMP-DET-19').Detail | Should -Be 'differs from the library: enabled'
        (Row $R 'DR-*' 'FMP-DET-22').Detail | Should -Match 'turned off by Sentinel'
        (Row $R 'DR-*' 'FMP-DET-23').Detail | Should -Be 'not in the workspace'
        @($R.Rows | Where-Object { $_.Id -like 'XR-*' -and $_.Status -eq 'Fail' }).Count | Should -Be 2
    }
    It 'ignores line endings, the way a duration is written and settings the service adds' {
        (Row $R 'DR-*' 'FMP-DET-01').Status | Should -Be 'Pass'
        (Run Rules).Result | Should -Be 'Pass'
    }
    It 'sees a changed item in a list' {
        $p = Changed november rules { param($v) $v[0].properties.entityMappings[0].fieldMappings[0].columnName = 'Other'; $v }
        (Row (Run Rules november $null $p) 'DR-01').Detail | Should -Be 'differs from the library: entityMappings'
    }
    It 'wants a new test after a change, but not after promotion' {
        (Row $R 'TS-*' 'FMP-DET-11').Detail | Should -Match 'changed since it fired'
        (Row $R 'TS-*' 'FMP-DET-15').Detail | Should -Match 'no test on record'
        $a = @(Get-SnLibrary -Settings (Lab))[0]; $h = Get-SnRuleHash -Rule $a
        $a.properties.incidentConfiguration = @{ createIncident = $false }; Get-SnRuleHash -Rule $a | Should -Be $h
        $a.properties.triggerThreshold = 3; Get-SnRuleHash -Rule $a | Should -Not -Be $h
    }
    It 'finds a query that doesn''t read its declared table' {
        $l = Join-Path $TestDrive 'lib2'; Copy-Item -Recurse (Join-Path $PSScriptRoot '../rules') $l
        $x = Read-SnJson -Path (Join-Path $l 'FMP-DET-23.json'); $x.tables = @('AuditLogs'); Write-SnJson -Path (Join-Path $l 'FMP-DET-23.json') -Value $x
        $s = Lab; $s.inputs.library = $l
        (Row (Run Rules november $s) 'TQ-*' 'FMP-DET-23').Detail | Should -Match 'declares AuditLogs'
    }
    It 'lists every library file in the Bicep template' {
        $b = Get-Content -Raw (Join-Path $PSScriptRoot '../deploy/rules.bicep')
        $want = @(Get-ChildItem (Join-Path $PSScriptRoot '../rules') -Filter '*.json' | ForEach-Object Name | Sort-Object)
        @([regex]::Matches($b, "rules/([^']+\.json)'") | ForEach-Object { $_.Groups[1].Value } | Sort-Object) | Should -Be $want
    }
}

Describe 'Cost' -Tag ch06 {
    It 'finds the unexplained table, the budget and the blind cut' {
        $r = Run Cost october
        (Row $r 'BV-*' 'ContosoApp_CL').Status | Should -Be 'Fail'
        (Row $r 'BG-01').Detail | Should -Be '1442.3 GB billable in 31 days against 1200 GB'
        (Row $r 'CUT-01').Detail | Should -Match 'hasn''t agreed; not tested since the cut: FMP-DET-19'
    }
    It 'passes in November' { (Run Cost).Result | Should -Be 'Pass' }
    It 'fails with no budget' { $s = Lab; $s.budgetGB = 0; (Row (Run Cost november $s) 'BG-01').Detail | Should -Match 'no budgetGB' }
    It 'fails a cut with no change record' {
        $s = Lab; $c = Import-Csv $s.inputs.cuts; $c[1].change = ''; $s.inputs.cuts = Csv $c
        (Row (Run Cost november $s) 'CUT-02').Detail | Should -Match 'no change record'
    }
}

Describe 'Portal move' -Tag ch07 {
    BeforeAll {
        $script:M = Run Move october
        function script:With([scriptblock]$Change) { $s = Lab; $j = Read-SnJson -Path $s.inputs.move; & $Change $j; $p = Join-Path $TestDrive "m-$([guid]::NewGuid()).json"; Write-SnJson -Path $p -Value $j; $s.inputs.move = $p; $s }
    }
    It 'finds what is left to do' {
        (Row $M 'MV-01').Detail | Should -Be 'not connected; 177 days until support in the Azure portal ends'
        @($M.Rows | Where-Object Status -EQ 'Fail' | ForEach-Object Id) | Should -Be @('PR-03', 'PR-05', 'AU-02', 'AU-03', 'EE-01', 'RB-01')
        (Row $M 'RB-01').Detail | Should -Match 'triage\.md line 3'
    }
    It 'passes in November' { (Run Move).Result | Should -Be 'Pass' }
    It 'fails after the date' { (Row (Invoke-SnMove -Settings (Lab october) -SnapshotPath (Snap october) -OutputPath (Join-Path $TestDrive 'm2') -AsOf 2027-04-01) 'MV-01').Status | Should -Be 'Fail' }
    It 'fails private-only queries' { (Row (Run Move november $null (Changed november workspace { param($v) $v.properties.publicNetworkAccessForQuery = 'Disabled'; $v })) 'PR-01').Status | Should -Be 'Fail' }
    It 'doesn''t match a field''s name inside a rule''s title' {
        $p = Changed november automation { param($v) $v[0].properties.displayName = 'IncidentTitle cleanup'; $v }
        (Row (Run Move november $null $p) 'AU-01').Status | Should -Be 'Pass'
    }
    It 'finds an old incident provider after the move' {
        $p = Changed november incidents { param($v) @($v) + @{ ProviderName = 'Azure Sentinel'; Incidents = 2; Last = '2026-11-29T10:00:00Z' } }
        (Row (Run Move november $null $p) 'IN-01').Detail | Should -Match 'Azure Sentinel'
    }
    It 'refuses a test that is out of order or older than the move' {
        (Row (Run Move november (With { param($j) $j.endToEndTest.alert = '2026-11-21T13:00:00Z' })) 'EE-01').Detail | Should -Match 'out of order: alert'
        (Row (Run Move november (With { param($j) $j.productionConnectedOn = '2026-11-25' })) 'EE-01').Detail | Should -Match 'before production'
    }
}
