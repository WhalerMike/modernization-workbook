#Requires -Version 7.1
<#
.SYNOPSIS
    Compares each table's plan and retention with the source register, and checks that evidence tables are
    exported. Writes results.csv and retention.csv. Workbook Ch 04.
.EXAMPLE
    ./Invoke-SnRetention.ps1 -SettingsPath tests/fixtures/settings.october.json -SnapshotPath tests/fixtures/snapshots/2026-10-05 -OutputPath out/retention -AsOf 2026-10-05T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/retention',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
Invoke-SnRetention -Settings $s -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-SnResult
