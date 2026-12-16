#Requires -Version 7.1
<#
.SYNOPSIS
    The tool register against the tenant's licenses: one mark per security function, and the tools with no owner
    or renewal date. Writes results.csv, functions.csv and owned-plans.csv. Workbook Ch 01.
.EXAMPLE
    ./Invoke-TsInventory.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-06-22 -OutputPath out/inventory -AsOf 2026-06-22T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/inventory',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsInventory -Settings $s -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
