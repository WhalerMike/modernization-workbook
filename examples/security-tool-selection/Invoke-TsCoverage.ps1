#Requires -Version 7.1
<#
.SYNOPSIS
    Compares each tool's device export with the inventory and the pass marks. For the full scope after a change,
    give -InventoryPath, -CoveragePath and -Tool. Writes results.csv, coverage.csv, devices.csv and
    requirement-results.csv. Workbook Ch 04.
.EXAMPLE
    ./Invoke-TsCoverage.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath out/coverage -AsOf 2026-07-31T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/coverage',
    [string]$InventoryPath,
    [string]$CoveragePath,
    [string[]]$Tool,
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
$p = @{}
foreach ($k in 'InventoryPath', 'CoveragePath', 'Tool') { if ($PSBoundParameters.ContainsKey($k)) { $p[$k] = $PSBoundParameters[$k] } }
Invoke-TsCoverage -Settings $s -OutputPath $OutputPath -AsOf $AsOf @p | Show-TsResult
