#Requires -Version 7.1
<#
.SYNOPSIS
    Puts the coverage and pilot runs side by side and checks the gap and decision records against them. Names no
    winner. Writes results.csv, matrix.csv and decision-numbers.md. Workbook Ch 06.
.EXAMPLE
    ./Invoke-TsDecision.ps1 -SettingsPath tests/fixtures/settings.lab.json -CoverageRun out/coverage -PilotRun out/pilot -OutputPath out/decision -AsOf 2026-08-10T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [Parameter(Mandatory)][string]$CoverageRun,
    [Parameter(Mandatory)][string]$PilotRun,
    [string]$OutputPath = 'out/decision',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsDecision -Settings $s -CoverageRun $CoverageRun -PilotRun $PilotRun -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
