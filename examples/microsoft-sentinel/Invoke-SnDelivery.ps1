#Requires -Version 7.1
<#
.SYNOPSIS
    Compares the snapshot with the source register: quiet tables, drops in volume, and the silence test. Writes
    results.csv, freshness.csv and volume.csv. Workbook Ch 03.
.EXAMPLE
    ./Invoke-SnDelivery.ps1 -SettingsPath tests/fixtures/settings.october.json -SnapshotPath tests/fixtures/snapshots/2026-10-05 -OutputPath out/delivery -AsOf 2026-10-05T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/delivery',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
Invoke-SnDelivery -Settings $s -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-SnResult
