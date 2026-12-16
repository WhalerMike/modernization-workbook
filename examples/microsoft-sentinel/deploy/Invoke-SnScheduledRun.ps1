#Requires -Version 7.1
<#
.SYNOPSIS
    The scheduled run for test or production: preflight, the snapshot, every check the settings have inputs for,
    and the changes since the approved snapshot, each recorded as evidence with the change record.
    Reads only. With -FixturePath it connects to nothing (a dry run). Workbook Ch 09.
.EXAMPLE
    ./deploy/Invoke-SnScheduledRun.ps1 -SettingsPath <settings-file> -RunRoot <run-folder> -EvidencePath <evidence-folder> -ChangeRecord <change-record>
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
Import-Module (Join-Path $PSScriptRoot '../powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
$o = @{}; if ($TestEvidencePath) { $o.TestEvidencePath = $TestEvidencePath }
$runner = if ($FixturePath) { New-SnFixtureRunner -Path $FixturePath } else { New-SnLiveRunner -Settings $s }
$r = Invoke-SnScheduledRun -Settings $s -Runner $runner -RunRoot $RunRoot -EvidencePath $EvidencePath -ChangeRecord $ChangeRecord -AsOf $AsOf -PreflightOverrides $o
foreach ($c in $r.Checks) { Write-Host (('{0,-14} {1,-8} {2,2} fail  {3,-5} {4}' -f $c.Task, $c.Result, $c.Fails, $c.Record, $c.Detail).TrimEnd()) }
Write-Host ("{0}: {1}. {2}" -f $r.Task, $r.Result, $r.Detail)
if ($r.Result -ne 'Pass') { exit 1 }
