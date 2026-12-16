#Requires -Version 7.1
# Pester 5: the runbook's preflight and scheduled run (Chapter 09), with stand-in modules and a fixture runner.
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '../../powershell/ToolSelection/ToolSelection.psm1') -Force
    $script:Fx = Join-Path $PSScriptRoot '../../tests/fixtures'
    function script:Settings([string]$Environment) {
        $s = Read-TsSettings -Path (Join-Path $Fx 'settings.reassess.json'); $s.environment = $Environment; $s.outputRoot = (Join-Path $TestDrive 'root'); $s
    }
    $script:Good = @('Microsoft.Graph.Authentication', 'Microsoft.Graph.Identity.DirectoryManagement')
    $script:AsOf = '2026-12-15T12:00:00Z'
    function script:Row($Run, $Id) { @($Run.Rows | Where-Object Id -EQ $Id)[0] }
    function script:Runner { New-TsFixtureRunner -Path (Join-Path $Fx 'tenant-december') }
}

Describe 'Preflight' -Tag ch09 {
    It 'passes in test with the modules installed' { (Test-TsPreflight -Settings (Settings test) -OutputPath (Join-Path $TestDrive 'p1') -AsOf $AsOf -Modules $Good).Result | Should -Be 'Pass' }
    It 'fails without the modules' { (Row (Test-TsPreflight -Settings (Settings test) -OutputPath (Join-Path $TestDrive 'p2') -AsOf $AsOf -Modules @()) 'PF-02').Status | Should -Be 'Fail' }
    It 'fails when the app''s certificate isn''t there' {
        $s = Settings test; $s.app = @{ appId = '11111111-1111-4111-8111-111111111111'; certificateThumbprint = 'ABC' }
        (Row (Test-TsPreflight -Settings $s -OutputPath (Join-Path $TestDrive 'p3') -AsOf $AsOf -Modules $Good -FindCertificate { $false }) 'PF-03').Status | Should -Be 'Fail'
    }
    It 'holds production without the test stage''s go/no-go' { (Row (Test-TsPreflight -Settings (Settings production) -OutputPath (Join-Path $TestDrive 'p4') -AsOf $AsOf -Modules $Good) 'PF-05').Status | Should -Be 'Fail' }
    It 'fails on the unfilled template' {
        $t = Get-Content (Join-Path $PSScriptRoot '../settings.template.json') -Raw
        $t | Should -Not -Match '[0-9a-f]{8}-[0-9a-f]{4}'
        { Read-TsSettings -Path (Join-Path $PSScriptRoot '../settings.template.json') } | Should -Throw
    }
}

Describe 'Scheduled run' -Tag ch09 {
    It 'records the preflight, the export, three checks and the summary' {
        $s = Settings test; $s.baselinePath = (Join-Path $Fx 'snapshots/2026-06-22'); $ev = Join-Path $TestDrive 'ev'
        $r = Invoke-TsScheduledRun -Settings $s -Runner (Runner) -RunRoot (Join-Path $TestDrive 'run') -EvidencePath $ev -ChangeRecord 'CHG-TEST-1' -AsOf $AsOf -PreflightOverrides @{ Modules = $Good }
        $r.Result | Should -Be 'Pass'
        @($r.Checks | ForEach-Object Task) | Should -Be @('inventory', 'authorization', 'reassess')
        @(Get-ChildItem (Join-Path $ev 'records')).Count | Should -Be 6
        @(Test-TsEvidence -EvidencePath $ev -Stage test | Where-Object Status -EQ 'Fail').Count | Should -Be 0
        $p = Settings production
        (Row (Test-TsPreflight -Settings $p -OutputPath (Join-Path $TestDrive 'p5') -AsOf $AsOf -Modules $Good -TestEvidencePath $ev) 'PF-05').Status | Should -Be 'Pass'
    }
    It 'stops after a failed preflight' {
        $r = Invoke-TsScheduledRun -Settings (Settings test) -Runner (Runner) -RunRoot (Join-Path $TestDrive 'run2') -EvidencePath (Join-Path $TestDrive 'ev2') -ChangeRecord 'CHG-TEST-2' -AsOf $AsOf -PreflightOverrides @{ Modules = @() }
        $r.Result | Should -Be 'Stopped'
        Join-Path $TestDrive 'run2/snapshot' | Should -Not -Exist
    }
    It 'refuses the lab environment' { { Invoke-TsScheduledRun -Settings (Settings lab) -Runner (Runner) -RunRoot (Join-Path $TestDrive 'r3') -EvidencePath (Join-Path $TestDrive 'e3') -ChangeRecord 'x' } | Should -Throw '*test or production*' }
}

Describe 'The live runner' -Tag ch09 {
    BeforeAll {
        # Stand-ins for the Microsoft Graph cmdlets, so the tenant check is tested without a tenant.
        function global:Get-MgContext { $global:TsTestContext }
        function global:Get-MgSubscribedSku { param([switch]$All) [pscustomobject]@{ SkuPartNumber = 'M365_G5_GCC' } }
    }
    AfterAll { Remove-Item Function:\Get-MgContext, Function:\Get-MgSubscribedSku -ErrorAction SilentlyContinue; Remove-Variable -Name TsTestContext -Scope Global -ErrorAction SilentlyContinue }
    It 'stops with no session and gives the command' { $global:TsTestContext = $null; { & (New-TsLiveRunner -Settings (Settings test)).Licenses } | Should -Throw '*Connect-MgGraph -Environment Global*LicenseAssignment.Read.All*' }
    It 'stops in another tenant' { $global:TsTestContext = [pscustomobject]@{ Environment = 'Global'; TenantId = 'other' }; { & (New-TsLiveRunner -Settings (Settings test)).Licenses } | Should -Throw '*different tenant*' }
    It 'reads in the right tenant' {
        $s = Settings test; $global:TsTestContext = [pscustomobject]@{ Environment = 'Global'; TenantId = $s.tenantId }
        (& (New-TsLiveRunner -Settings $s).Licenses).SkuPartNumber | Should -Be 'M365_G5_GCC'
    }
}
