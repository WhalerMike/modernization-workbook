#Requires -Version 7.1
<#
.SYNOPSIS
    Every check the case has inputs for, in the guide's order, each recorded as evidence when -EvidencePath is
    given. Workbook Ch 08.
.EXAMPLE
    ./Invoke-SnCaseRun.ps1 -SettingsPath tests/fixtures/settings.november.json -SnapshotPath tests/fixtures/snapshots/2026-11-30 -RunRoot out/case -EvidencePath out/evidence -AsOf 2026-11-30T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$RunRoot = 'out/case',
    [string]$BaselinePath,
    [string]$EvidencePath,
    [string]$ChangeRecord = '',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
$p = @{ Settings = $s; SnapshotPath = $SnapshotPath; RunRoot = $RunRoot; AsOf = $AsOf; ChangeRecord = $ChangeRecord }
if ($BaselinePath) { $p.BaselinePath = $BaselinePath }
if ($EvidencePath) { $p.EvidencePath = $EvidencePath }
$rows = @(Invoke-SnRunAll @p)
foreach ($r in $rows) { Write-Host (('{0,-14} {1,-8} {2,2} fail  {3,-5} {4}' -f $r.Task, $r.Result, $r.Fails, $r.Record, $r.Detail).TrimEnd()) }
if (@($rows | Where-Object Result -EQ 'Error').Count) { exit 1 }
