#Requires -Version 7.1
<#
.SYNOPSIS
    What changed between the approved snapshot and a new one, the rules that failed to run, and the rule changes
    nobody deployed. Writes results.csv and drift.csv. Workbook Ch 08.
.EXAMPLE
    ./Invoke-SnOperate.ps1 -SettingsPath tests/fixtures/settings.december.json -BaselinePath tests/fixtures/snapshots/2026-11-30 -SnapshotPath tests/fixtures/snapshots/2026-12-14 -OutputPath out/operate -AsOf 2026-12-14T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$BaselinePath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/operate',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
Invoke-SnOperate -Settings $s -BaselinePath $BaselinePath -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-SnResult
