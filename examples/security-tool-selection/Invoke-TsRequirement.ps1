#Requires -Version 7.1
<#
.SYNOPSIS
    Checks the requirement record and the pilot plan: sources, tests, pass marks, no product named, signed in
    order, and unchanged since the plan was signed. Writes results.csv. Workbook Ch 02.
.EXAMPLE
    ./Invoke-TsRequirement.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath out/requirement -AsOf 2026-06-22T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/requirement',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsRequirement -Settings $s -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
