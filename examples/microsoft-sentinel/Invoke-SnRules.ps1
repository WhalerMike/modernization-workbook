#Requires -Version 7.1
<#
.SYNOPSIS
    Compares the workspace's analytics rules with the library, query text included, and checks that each rule
    has fired in a test of its present version. Writes results.csv, rules.csv and extra-rules.csv. Workbook Ch 05.
.EXAMPLE
    ./Invoke-SnRules.ps1 -SettingsPath tests/fixtures/settings.october.json -SnapshotPath tests/fixtures/snapshots/2026-10-05 -OutputPath out/rules -AsOf 2026-10-05T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/rules',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
Invoke-SnRules -Settings $s -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-SnResult
