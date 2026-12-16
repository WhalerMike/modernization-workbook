#Requires -Version 7.1
<#
.SYNOPSIS
    The scheduled reassessment for test or production: preflight, the snapshot, the register and authorization
    checks, and the triggers since the last approved snapshot, each recorded as evidence with the change record.
    Reads only. With -FixturePath it connects to nothing (a dry run). Workbook Ch 09.
.EXAMPLE
    ./deploy/Invoke-TsScheduledRun.ps1 -SettingsPath <settings-file> -RunRoot <run-folder> -EvidencePath <evidence-folder> -ChangeRecord <change-record>
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$RunRoot,
    [Parameter(Mandatory)][string]$EvidencePath,
    [Parameter(Mandatory)][string]$ChangeRecord,
    [string]$TestEvidencePath,
    [string]$FixturePath,
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '../powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
$o = @{}; if ($TestEvidencePath) { $o.TestEvidencePath = $TestEvidencePath }
$runner = if ($FixturePath) { New-TsFixtureRunner -Path $FixturePath } else { New-TsLiveRunner -Settings $s }
$r = Invoke-TsScheduledRun -Settings $s -Runner $runner -RunRoot $RunRoot -EvidencePath $EvidencePath -ChangeRecord $ChangeRecord -AsOf $AsOf -PreflightOverrides $o
foreach ($c in $r.Checks) { Write-Host (('{0,-14} {1,-8} {2,2} fail  {3,-5} {4}' -f $c.Task, $c.Result, $c.Fails, $c.Record, $c.Detail).TrimEnd()) }
Write-Host ("{0}: {1}. {2}" -f $r.Task, $r.Result, $r.Detail)
if ($r.Result -ne 'Pass') { exit 1 }
