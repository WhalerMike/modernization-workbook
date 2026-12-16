#Requires -Version 7.1
<#
.SYNOPSIS
    Checks the move to the chosen tool: no unwatched day, the detections moved and tested, the old logs kept.
    Writes results.csv and monitoring-gaps.csv. Workbook Ch 07.
.EXAMPLE
    ./Invoke-TsChange.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath out/change -AsOf 2026-09-21T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/change',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsChange -Settings $s -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
