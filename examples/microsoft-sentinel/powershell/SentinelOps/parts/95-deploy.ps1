# Chapter 09: the runbook for test and production. Preflight, then the scheduled monthly run.

function Test-SnPreflight {
    <#
    .SYNOPSIS
        The checks before a run in test or production: PF-01 settings and inputs; PF-02 the Az modules; PF-03
        the app-only certificate, when the settings use one; PF-04 the output folder is writable; PF-05
        production only: the test stage's evidence passes its go/no-go. Writes a run folder.
    .EXAMPLE
        Test-SnPreflight -Settings $s -OutputPath out/preflight -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf,
        [string[]]$Modules = @(Get-Module -ListAvailable Az.Accounts, Az.OperationalInsights | ForEach-Object Name | Sort-Object -Unique),
        [scriptblock]$FindCertificate = { param($Thumbprint) [bool](Get-ChildItem -Path Cert:\CurrentUser\My, Cert:\LocalMachine\My -ErrorAction SilentlyContinue | Where-Object Thumbprint -EQ $Thumbprint) },
        [string]$TestEvidencePath)
    $out = New-SnRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new()
    $miss = @(foreach ($k in 'register', 'library') { if (-not (Test-SnInput -Settings $Settings -Name $k)) { $k } })
    $rows.Add((New-SnCheck -Id 'PF-01' -Status $(if ($miss.Count) { 'Fail' } else { 'Pass' }) -Subject 'Settings and inputs' -Detail $(if ($miss.Count) { "missing or a placeholder: $($miss -join ', ')" } else { "$($Settings.environment), $($Settings.cloud), workspace $($Settings.workspaceName)" })))
    $no = @('Az.Accounts', 'Az.OperationalInsights' | Where-Object { $_ -notin $Modules })
    $rows.Add((New-SnCheck -Id 'PF-02' -Status $(if ($no.Count) { 'Fail' } else { 'Pass' }) -Subject 'Az modules' -Detail $(if ($no.Count) { "not installed: $($no -join ', ')" } else { 'installed' })))
    $app = Get-SnV $Settings 'app'
    if ($app -and -not (Test-SnPlaceholder "$(Get-SnV $app 'appId')")) {
        $ok = & $FindCertificate "$(Get-SnV $app 'certificateThumbprint')"
        $rows.Add((New-SnCheck -Id 'PF-03' -Status $(if ($ok) { 'Pass' } else { 'Fail' }) -Subject 'App-only certificate' -Detail $(if ($ok) { 'certificate found' } else { 'the certificate isn''t in the CurrentUser or LocalMachine store' })))
    } else { $rows.Add((New-SnCheck -Id 'PF-03' -Status Info -Subject 'App-only certificate' -Detail 'not used: a person signs in')) }
    $root = if (Test-SnPlaceholder "$(Get-SnV $Settings 'outputRoot')") { $out } else { "$($Settings.outputRoot)" }
    $probe = Join-Path $root "write-test-$([guid]::NewGuid().ToString('N')).tmp"
    $w = try { Write-SnText -Path $probe -Text 'x'; Remove-Item -LiteralPath $probe -Force; $true } catch { $false }
    $rows.Add((New-SnCheck -Id 'PF-04' -Status $(if ($w) { 'Pass' } else { 'Fail' }) -Subject 'Output folder' -Detail $(if ($w) { 'writable' } else { 'can''t write to the output root' })))
    if ($Settings.environment -eq 'production') {
        $g = @(if ($TestEvidencePath -and (Test-Path -LiteralPath $TestEvidencePath)) { Test-SnEvidence -EvidencePath $TestEvidencePath -Stage test })
        $bad = @($g | Where-Object Status -EQ 'Fail')
        $rows.Add((New-SnCheck -Id 'PF-05' -Status $(if ($g.Count -and -not $bad.Count) { 'Pass' } else { 'Fail' }) -Subject 'Test stage go/no-go' -Detail $(if (-not $g.Count) { 'no test-stage evidence given (-TestEvidencePath)' } elseif ($bad.Count) { "not ready: $(@($bad | ForEach-Object Check) -join ', ')" } else { 'every test-stage step has a passing record' })))
    }
    Complete-SnRun -Task preflight -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -Mode 'Preflight'
}

function Invoke-SnScheduledRun {
    <#
    .SYNOPSIS
        The scheduled run in test or production: preflight (stops on a failure), the snapshot, every check the
        settings have inputs for, and a summary. Every run folder is recorded as evidence with the change
        record. settings.baselinePath names the approved snapshot the monthly check compares with.
    .EXAMPLE
        Invoke-SnScheduledRun -Settings $s -Runner (New-SnLiveRunner -Settings $s) -RunRoot out/2027-01 -EvidencePath out/evidence -ChangeRecord CHG-2001
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][hashtable]$Runner, [Parameter(Mandatory)][string]$RunRoot,
        [Parameter(Mandatory)][string]$EvidencePath, [Parameter(Mandatory)][string]$ChangeRecord, [string]$AsOf = ([DateTime]::UtcNow.ToString('o')),
        [hashtable]$PreflightOverrides = @{})
    if ($Settings.environment -notin 'test', 'production') { throw "A scheduled run is for test or production, not '$($Settings.environment)'." }
    New-Item -ItemType Directory -Force -Path $RunRoot | Out-Null
    $ev = @{ EvidencePath = $EvidencePath; AsOf = $AsOf; ChangeRecord = $ChangeRecord }
    $pf = Test-SnPreflight -Settings $Settings -OutputPath (Join-Path $RunRoot 'preflight') -AsOf $AsOf @PreflightOverrides
    $null = Write-SnEvidence @ev -RunPath $pf.OutputPath -Command 'scheduled run: preflight'
    if ($pf.Result -ne 'Pass') {
        return [pscustomobject]@{ Task = 'scheduled-run'; Result = 'Stopped'; Detail = 'preflight failed: ' + (@($pf.Rows | Where-Object Status -EQ 'Fail' | ForEach-Object Id) -join ', '); Checks = @() }
    }
    $snap = Join-Path $RunRoot 'snapshot'
    $ex = Export-SnSnapshot -Settings $Settings -Runner $Runner -OutputPath $snap -AsOf $AsOf
    $null = Write-SnEvidence @ev -RunPath $ex.OutputPath -Command 'scheduled run: export'
    $p = @{ Settings = $Settings; SnapshotPath = $snap; RunRoot = (Join-Path $RunRoot 'checks'); AsOf = $AsOf; EvidencePath = $EvidencePath; ChangeRecord = $ChangeRecord }
    if (-not (Test-SnPlaceholder "$(Get-SnV $Settings 'baselinePath')")) { $p.BaselinePath = "$($Settings.baselinePath)" }
    $rows = @(Invoke-SnRunAll @p)
    $sum = New-SnRunFolder -OutputPath (Join-Path $RunRoot 'scheduled-run')
    Write-SnCsv -Path (Join-Path $sum 'checks.csv') -Rows $rows -Columns Task, Result, Fails, Record, Detail
    $res = if (@($rows | Where-Object Result -EQ 'Error').Count) { 'Fail' } else { 'Pass' }
    $null = Write-SnManifest -OutputPath $sum -Task 'scheduled-run' -AsOf $AsOf -Settings $Settings -Result $res -Mode $Runner.Mode -SnapshotPath $snap -Extra @{ changeRecord = $ChangeRecord }
    $null = Write-SnEvidence @ev -RunPath $sum -Command 'scheduled run: summary'
    [pscustomobject]@{ Task = 'scheduled-run'; Result = $res; Detail = "$($rows.Count) check(s); $(@($rows | Where-Object Fails -GT 0).Count) with findings"; Checks = $rows }
}
