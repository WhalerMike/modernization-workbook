#Requires -Version 7.1
<#
.SYNOPSIS
    Compares the last approved snapshot with a new one and reports every reassessment trigger. Writes results.csv
    and changes.csv. Workbook Ch 08.
.EXAMPLE
    ./Invoke-TsReassess.ps1 -SettingsPath tests/fixtures/settings.reassess.json -BaselinePath tests/fixtures/snapshots/2026-06-22 -SnapshotPath tests/fixtures/snapshots/2026-12-15 -OutputPath out/reassess -AsOf 2026-12-15T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$BaselinePath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/reassess',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsReassess -Settings $s -BaselinePath $BaselinePath -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
