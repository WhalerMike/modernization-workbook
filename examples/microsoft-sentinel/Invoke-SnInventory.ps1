#Requires -Version 7.1
<#
.SYNOPSIS
    What the workspace holds: its settings, every table that receives data, every rule marked library, template,
    built-in or unknown, and who can change it. Writes results.csv, tables.csv, rules.csv and access.csv. Workbook Ch 01.
.EXAMPLE
    ./Invoke-SnInventory.ps1 -SettingsPath tests/fixtures/settings.october.json -SnapshotPath tests/fixtures/snapshots/2026-10-05 -OutputPath out/inventory -AsOf 2026-10-05T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/inventory',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
Invoke-SnInventory -Settings $s -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-SnResult
