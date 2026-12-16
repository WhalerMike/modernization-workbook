#Requires -Version 7.1
<#
.SYNOPSIS
    Checks the shortlist against the snapshot's FedRAMP listings. Writes results.csv and fedramp-status.csv.
    Workbook Ch 03.
.EXAMPLE
    ./Invoke-TsAuthorization.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-06-22 -OutputPath out/authorization -AsOf 2026-06-22T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$SnapshotPath,
    [string]$OutputPath = 'out/authorization',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsAuthorization -Settings $s -SnapshotPath $SnapshotPath -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
