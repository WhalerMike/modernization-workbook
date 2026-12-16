# Chapter 09: the runbook for test and production. Preflight, then the scheduled reassessment.

function Test-TsPreflight {
    <#
    .SYNOPSIS
        The checks before a run in test or production: PF-01 settings and inputs; PF-02 the Microsoft Graph
        modules; PF-03 the app-only certificate, when the settings use one; PF-04 the output folder is
        writable; PF-05 production only: the test stage's evidence passes its go/no-go. Writes a run folder.
    .EXAMPLE
        Test-TsPreflight -Settings $s -OutputPath out/preflight -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf,
        [string[]]$Modules = @(Get-Module -ListAvailable Microsoft.Graph.Authentication, Microsoft.Graph.Identity.DirectoryManagement | ForEach-Object Name | Sort-Object -Unique),
        [scriptblock]$FindCertificate = { param($Thumbprint) [bool](Get-ChildItem -Path Cert:\CurrentUser\My, Cert:\LocalMachine\My -ErrorAction SilentlyContinue | Where-Object Thumbprint -EQ $Thumbprint) },
        [string]$TestEvidencePath)
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new()
    $miss = @(foreach ($k in 'tools', 'candidates') { if (-not (Test-TsInput -Settings $Settings -Name $k)) { $k } })
    $rows.Add((New-TsCheck -Id 'PF-01' -Status $(if ($miss.Count) { 'Fail' } else { 'Pass' }) -Subject 'Settings and inputs' -Detail $(if ($miss.Count) { "missing or a placeholder: $($miss -join ', ')" } else { "$($Settings.environment), $($Settings.cloud), tenant $($Settings.tenantDomain)" })))
    $no = @('Microsoft.Graph.Authentication', 'Microsoft.Graph.Identity.DirectoryManagement' | Where-Object { $_ -notin $Modules })
    $rows.Add((New-TsCheck -Id 'PF-02' -Status $(if ($no.Count) { 'Fail' } else { 'Pass' }) -Subject 'Microsoft Graph modules' -Detail $(if ($no.Count) { "not installed: $($no -join ', ')" } else { 'installed' })))
    $app = Get-TsV $Settings 'app'
    if ($app -and -not (Test-TsPlaceholder "$(Get-TsV $app 'appId')")) {
        $ok = & $FindCertificate "$(Get-TsV $app 'certificateThumbprint')"
        $rows.Add((New-TsCheck -Id 'PF-03' -Status $(if ($ok) { 'Pass' } else { 'Fail' }) -Subject 'App-only certificate' -Detail $(if ($ok) { 'certificate found' } else { 'the certificate isn''t in the CurrentUser or LocalMachine store' })))
    } else { $rows.Add((New-TsCheck -Id 'PF-03' -Status Info -Subject 'App-only certificate' -Detail 'not used: delegated sign-in')) }
    $root = if (Test-TsPlaceholder "$(Get-TsV $Settings 'outputRoot')") { $out } else { "$($Settings.outputRoot)" }
    $probe = Join-Path $root "write-test-$([guid]::NewGuid().ToString('N')).tmp"
    $w = try { Write-TsText -Path $probe -Text 'x'; Remove-Item -LiteralPath $probe -Force; $true } catch { $false }
    $rows.Add((New-TsCheck -Id 'PF-04' -Status $(if ($w) { 'Pass' } else { 'Fail' }) -Subject 'Output folder' -Detail $(if ($w) { 'writable' } else { 'can''t write to the output root' })))
    if ($Settings.environment -eq 'production') {
        $g = @(if ($TestEvidencePath -and (Test-Path -LiteralPath $TestEvidencePath)) { Test-TsEvidence -EvidencePath $TestEvidencePath -Stage test })
        $bad = @($g | Where-Object Status -EQ 'Fail')
        $rows.Add((New-TsCheck -Id 'PF-05' -Status $(if ($g.Count -and -not $bad.Count) { 'Pass' } else { 'Fail' }) -Subject 'Test stage go/no-go' -Detail $(if (-not $g.Count) { 'no test-stage evidence given (-TestEvidencePath)' } elseif ($bad.Count) { "not ready: $(@($bad | ForEach-Object Check) -join ', ')" } else { 'every test-stage step has a passing record' })))
    }
    Complete-TsRun -Task preflight -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -Mode 'Preflight'
}

function Invoke-TsScheduledRun {
    <#
    .SYNOPSIS
        The scheduled reassessment in test or production: preflight (stops on a failure), the snapshot, the
        register and authorization checks, the reassessment against the last approved snapshot
        (settings.baselinePath), and a summary. Every run folder is recorded as evidence with the change record.
    .EXAMPLE
        Invoke-TsScheduledRun -Settings $s -Runner (New-TsLiveRunner -Settings $s) -RunRoot out/2027-01 -EvidencePath out/evidence -ChangeRecord CHG-2001
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][hashtable]$Runner, [Parameter(Mandatory)][string]$RunRoot,
        [Parameter(Mandatory)][string]$EvidencePath, [Parameter(Mandatory)][string]$ChangeRecord, [string]$AsOf = ([DateTime]::UtcNow.ToString('o')),
        [hashtable]$PreflightOverrides = @{})
    if ($Settings.environment -notin 'test', 'production') { throw "A scheduled run is for test or production, not '$($Settings.environment)'." }
    New-Item -ItemType Directory -Force -Path $RunRoot | Out-Null
    $ev = @{ EvidencePath = $EvidencePath; AsOf = $AsOf; ChangeRecord = $ChangeRecord }
    $pf = Test-TsPreflight -Settings $Settings -OutputPath (Join-Path $RunRoot 'preflight') -AsOf $AsOf @PreflightOverrides
    $null = Write-TsEvidence @ev -RunPath $pf.OutputPath -Command 'scheduled run: preflight'
    if ($pf.Result -ne 'Pass') {
        return [pscustomobject]@{ Task = 'scheduled-run'; Result = 'Stopped'; Detail = 'preflight failed: ' + (@($pf.Rows | Where-Object Status -EQ 'Fail' | ForEach-Object Id) -join ', '); Checks = @() }
    }
    $snap = Join-Path $RunRoot 'snapshot'
    $ex = Export-TsSnapshot -Settings $Settings -Runner $Runner -OutputPath $snap -AsOf $AsOf
    $null = Write-TsEvidence @ev -RunPath $ex.OutputPath -Command 'scheduled run: export'
    $p = @{ Settings = $Settings; SnapshotPath = $snap; RunRoot = (Join-Path $RunRoot 'checks'); AsOf = $AsOf; EvidencePath = $EvidencePath; ChangeRecord = $ChangeRecord; Tasks = @('inventory', 'authorization', 'reassess') }
    if (-not (Test-TsPlaceholder "$(Get-TsV $Settings 'baselinePath')")) { $p.BaselinePath = "$($Settings.baselinePath)" }
    $rows = @(Invoke-TsRunAll @p)
    $sum = New-TsRunFolder -OutputPath (Join-Path $RunRoot 'scheduled-run')
    Write-TsCsv -Path (Join-Path $sum 'checks.csv') -Rows $rows -Columns Task, Result, Fails, Record, Detail
    $res = if (@($rows | Where-Object Result -EQ 'Error').Count) { 'Fail' } else { 'Pass' }
    $null = Write-TsManifest -OutputPath $sum -Task 'scheduled-run' -AsOf $AsOf -Settings $Settings -Result $res -Mode $Runner.Mode -SnapshotPath $snap -Extra @{ changeRecord = $ChangeRecord }
    $null = Write-TsEvidence @ev -RunPath $sum -Command 'scheduled run: summary'
    [pscustomobject]@{ Task = 'scheduled-run'; Result = $res; Detail = "$($rows.Count) check(s); $(@($rows | Where-Object Fails -GT 0).Count) with findings"; Checks = $rows }
}
