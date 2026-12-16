#Requires -Version 7.1
<#
.SYNOPSIS
    Checks that the old tool, its accounts, keys, exclusions, connectors, data and contract are gone. Writes
    results.csv. Workbook Ch 07.
.EXAMPLE
    ./Invoke-TsRetirement.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath out/retirement -AsOf 2026-10-30T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/retirement',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
Invoke-TsRetirement -Settings $s -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
