#Requires -Version 7.1
<#
.SYNOPSIS
    Checks the pilot's results against its plan: antivirus mode, every test for every tool, evidence files,
    approved windows, analyst hours and cost. Writes results.csv, detections.csv, effort.csv, cost.csv and
    requirement-results.csv. Workbook Ch 05.
.EXAMPLE
    ./Invoke-TsPilot.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath out/pilot -AsOf 2026-07-31T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/pilot',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsPilot -Settings $s -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
