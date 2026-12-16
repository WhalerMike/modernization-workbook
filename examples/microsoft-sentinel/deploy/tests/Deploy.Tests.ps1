#Requires -Version 7.1
# Pester 5: the runbook's preflight and scheduled run (Chapter 09), with stand-in modules, and the live reads
# against stand-in Azure cmdlets. Connects to nothing.
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '../../powershell/SentinelOps/SentinelOps.psm1') -Force
    $script:Fx = Join-Path $PSScriptRoot '../../tests/fixtures'
    $script:Good = @('Az.Accounts', 'Az.OperationalInsights')
    function script:Settings([string]$Environment, [string]$Month = 'november') {
        $s = Read-SnSettings -Path (Join-Path $Fx "settings.$Month.json"); $s.environment = $Environment; $s.outputRoot = (Join-Path $TestDrive 'root'); $s
    }
    function script:Row($Run, $Id) { @($Run.Rows | Where-Object Id -EQ $Id)[0] }
    function script:Runner([string]$Month) { New-SnFixtureRunner -Path (Join-Path $Fx "workspace-$Month") }
}

Describe 'Preflight' -Tag ch09 {
    BeforeAll { function script:Pf($Settings, $Extra = @{}) { $p = @{ Settings = $Settings; OutputPath = (Join-Path $TestDrive "p-$([guid]::NewGuid().ToString('N'))"); AsOf = '2026-11-30T12:00:00Z'; Modules = $Good } + $Extra; Test-SnPreflight @p } }
    It 'passes in test with the modules installed' { (Pf (Settings test)).Result | Should -Be 'Pass' }
    It 'fails without the modules' { (Row (Test-SnPreflight -Settings (Settings test) -OutputPath (Join-Path $TestDrive 'p2') -AsOf 2026-11-30 -Modules @()) 'PF-02').Status | Should -Be 'Fail' }
    It 'fails when the app''s certificate isn''t there' {
        $s = Settings test; $s.app = @{ appId = '11111111-1111-4111-8111-111111111111'; certificateThumbprint = 'ABC' }
        (Row (Pf $s @{ FindCertificate = { $false } }) 'PF-03').Status | Should -Be 'Fail'
    }
    It 'holds production without the test stage''s go/no-go' { (Row (Pf (Settings production)) 'PF-05').Status | Should -Be 'Fail' }
    It 'fails on the unfilled template' {
        $t = Get-Content (Join-Path $PSScriptRoot '../settings.template.json') -Raw
        $t | Should -Not -Match '[0-9a-f]{8}-[0-9a-f]{4}'
        { Read-SnSettings -Path (Join-Path $PSScriptRoot '../settings.template.json') } | Should -Throw
    }
}

Describe 'Scheduled run' -Tag ch09 {
    It 'passes the test stage in November and then lets production through preflight' {
        $ev = Join-Path $TestDrive 'ev'
        $r = Invoke-SnScheduledRun -Settings (Settings test) -Runner (Runner november) -RunRoot (Join-Path $TestDrive 'run') -EvidencePath $ev -ChangeRecord 'CHG-TEST-1' -AsOf 2026-11-30T12:00:00Z -PreflightOverrides @{ Modules = $Good }
        $r.Result | Should -Be 'Pass'
        @(Get-ChildItem (Join-Path $ev 'records')).Count | Should -Be 10 -Because 'preflight, export, seven checks and the summary'
        @(Test-SnEvidence -EvidencePath $ev -Stage test | Where-Object Status -EQ 'Fail').Count | Should -Be 0
        (Row (Pf (Settings production) @{ TestEvidencePath = $ev }) 'PF-05').Status | Should -Be 'Pass'
    }
    It 'reports findings without hiding them, and fails the stage' {
        $s = Settings test december; $s.baselinePath = (Join-Path $Fx 'snapshots/2026-11-30'); $ev = Join-Path $TestDrive 'ev-dec'
        $r = Invoke-SnScheduledRun -Settings $s -Runner (Runner december) -RunRoot (Join-Path $TestDrive 'run-dec') -EvidencePath $ev -ChangeRecord 'CHG-TEST-2' -AsOf 2026-12-14T12:00:00Z -PreflightOverrides @{ Modules = $Good }
        $r.Detail | Should -Be '8 check(s); 3 with findings'
        @(Test-SnEvidence -EvidencePath $ev -Stage test | Where-Object Status -EQ 'Fail' | ForEach-Object Check) | Should -Be @('STEP-RETENTION', 'STEP-RULES')
    }
    It 'stops after a failed preflight' {
        $r = Invoke-SnScheduledRun -Settings (Settings test) -Runner (Runner november) -RunRoot (Join-Path $TestDrive 'run2') -EvidencePath (Join-Path $TestDrive 'ev2') -ChangeRecord 'CHG-TEST-3' -AsOf 2026-11-30 -PreflightOverrides @{ Modules = @() }
        $r.Result | Should -Be 'Stopped'
        Join-Path $TestDrive 'run2/snapshot' | Should -Not -Exist
    }
    It 'refuses the lab environment' { { Invoke-SnScheduledRun -Settings (Settings lab) -Runner (Runner november) -RunRoot (Join-Path $TestDrive 'r3') -EvidencePath (Join-Path $TestDrive 'e3') -ChangeRecord 'x' } | Should -Throw '*test or production*' }
}

Describe 'The live reads' -Tag ch09 {
    BeforeAll {
        # Stand-ins for the Az cmdlets, so the session checks, paging and errors are tested without a tenant.
        function global:Get-AzContext { $global:SnTestContext }
        function global:Invoke-AzRestMethod {
            param($Method, $Path)
            $global:SnTestPaths += "$Method $Path"
            if ($global:SnTestStatus) { return [pscustomobject]@{ StatusCode = $global:SnTestStatus; Content = '' } }
            $c = if ($Path -match 'workspaces/contoso-sentinel\?') { '{"properties":{"customerId":"ws-guid"}}' }
            elseif ($Path -match 'skip=2') { '{"value":[{"name":"b"}]}' }
            else { '{"value":[{"name":"a"}],"nextLink":"https://management.azure.com/next?api-version=1&skip=2"}' }
            [pscustomobject]@{ StatusCode = 200; Content = $c }
        }
        function global:Invoke-AzOperationalInsightsQuery { param($WorkspaceId, $Query) $global:SnTestPaths += "KQL $WorkspaceId"; [pscustomobject]@{ Results = @([pscustomobject]@{ TableName = 'Syslog' }) } }
        $script:S = Settings test
        $script:Calls = @{}; foreach ($c in (Read-SnJson -Path (Join-Path $PSScriptRoot '../../config/calls.json')).calls) { $Calls[$c.id] = $c }
        function script:Session([string]$Environment = 'AzureCloud', [string]$Tenant = $S.tenantId, [string]$Sub = $S.subscriptionId) {
            $global:SnTestContext = [pscustomobject]@{ Environment = $Environment; Tenant = [pscustomobject]@{ Id = $Tenant }; Subscription = [pscustomobject]@{ Id = $Sub } }
            $global:SnTestPaths = @(); $global:SnTestStatus = 0
        }
    }
    AfterAll { Remove-Item Function:\Get-AzContext, Function:\Invoke-AzRestMethod, Function:\Invoke-AzOperationalInsightsQuery -ErrorAction SilentlyContinue; Remove-Variable -Name SnTestContext, SnTestPaths, SnTestStatus -Scope Global -ErrorAction SilentlyContinue }
    It 'stops with no session and gives the command' { $global:SnTestContext = $null; { & (New-SnLiveRunner -Settings $S).Read $Calls.rules '' } | Should -Throw '*Connect-AzAccount -Environment AzureCloud*' }
    It 'stops in another cloud, tenant or subscription' {
        Session 'OtherCloud'; { & (New-SnLiveRunner -Settings $S).Read $Calls.rules '' } | Should -Throw '*not ''AzureCloud''*'
        Session 'AzureCloud' 'other'; { & (New-SnLiveRunner -Settings $S).Read $Calls.rules '' } | Should -Throw '*different tenant*'
        Session 'AzureCloud' $S.tenantId 'other'; { & (New-SnLiveRunner -Settings $S).Read $Calls.rules '' } | Should -Throw '*different subscription*'
    }
    It 'follows nextLink and only ever sends GET' {
        Session
        @(& (New-SnLiveRunner -Settings $S).Read $Calls.rules '' | ForEach-Object { $_.name }) | Should -Be @('a', 'b')
        $global:SnTestPaths[0] | Should -Match '^GET /subscriptions/.*/providers/Microsoft\.SecurityInsights/alertRules\?api-version=2025-09-01$'
        @($global:SnTestPaths | Where-Object { $_ -notlike 'GET *' }).Count | Should -Be 0
    }
    It 'queries with the workspace ID it read' {
        Session; $r = New-SnLiveRunner -Settings $S
        { & $r.Read $Calls.freshness 'x' } | Should -Throw '*has to be read before*'
        $null = & $r.Read $Calls.workspace ''
        @(& $r.Read $Calls.freshness 'x')[0].TableName | Should -Be 'Syslog'
        $global:SnTestPaths[-1] | Should -Be 'KQL ws-guid'
    }
    It 'stops on a refused read' { Session; $global:SnTestStatus = 403; { & (New-SnLiveRunner -Settings $S).Read $Calls.rules '' } | Should -Throw '*HTTP 403*' }
}
